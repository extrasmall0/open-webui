from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from open_webui.utils import oauth


class _MockResponse:
    def __init__(self, status=200, payload=None, headers=None):
        self.status = status
        self._payload = payload or {}
        self.headers = headers or {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    async def json(self):
        return self._payload


class _MockSession:
    def __init__(self, responses):
        self._responses = list(responses)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    def get(self, *args, **kwargs):
        return self._responses.pop(0)


@pytest.mark.asyncio
async def test_get_protected_resource_metadata_collects_resource_scopes(monkeypatch):
    metadata_payload = {
        'resource': 'https://agent365.example.com/mcp',
        'authorization_servers': ['https://login.example.com/tenant'],
        'scopes_supported': ['openid', 'offline_access'],
    }

    class _ProtectedResourceSession:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        def post(self, *args, **kwargs):
            return _MockResponse(
                status=401,
                headers={
                    'WWW-Authenticate': 'Bearer resource_metadata="https://agent365.example.com/.well-known/oauth-protected-resource/mcp"'
                },
            )

        def get(self, *args, **kwargs):
            return _MockResponse(status=200, payload=metadata_payload)

    monkeypatch.setattr(oauth.aiohttp, 'ClientSession', lambda *args, **kwargs: _ProtectedResourceSession())

    metadata = await oauth.get_protected_resource_metadata('https://agent365.example.com/mcp')

    assert metadata.resource == metadata_payload['resource']
    assert metadata.authorization_servers == metadata_payload['authorization_servers']
    assert metadata.scopes_supported == metadata_payload['scopes_supported']


@pytest.mark.asyncio
async def test_static_oauth_prefers_protected_resource_scopes(monkeypatch):
    request = SimpleNamespace(
        app=SimpleNamespace(state=SimpleNamespace(config=SimpleNamespace(WEBUI_URL='https://openwebui.example.com'))),
        base_url='https://fallback.example.com',
    )
    resource_metadata = oauth.ProtectedResourceMetadata(
        resource='https://agent365.example.com/mcp',
        authorization_servers=['https://login.example.com/tenant'],
        scopes_supported=['resource.read', 'offline_access'],
    )
    oauth_metadata_payload = {
        'issuer': 'https://login.example.com/tenant',
        'authorization_endpoint': 'https://login.example.com/tenant/authorize',
        'token_endpoint': 'https://login.example.com/tenant/token',
        'scopes_supported': ['global.scope'],
        'token_endpoint_auth_methods_supported': ['client_secret_post'],
    }

    monkeypatch.setattr(oauth, 'get_protected_resource_metadata', AsyncMock(return_value=resource_metadata))
    monkeypatch.setattr(
        oauth.aiohttp,
        'ClientSession',
        lambda *args, **kwargs: _MockSession([_MockResponse(status=200, payload=oauth_metadata_payload)]),
    )

    client_info = await oauth.get_oauth_client_info_with_static_credentials(
        request=request,
        client_id='client-row-id',
        oauth_server_url='https://agent365.example.com/mcp',
        oauth_client_id='static-client-id',
        oauth_client_secret='static-secret',
    )

    assert client_info.scope == 'resource.read offline_access'
    assert client_info.resource == 'https://agent365.example.com/mcp'
    assert [str(uri) for uri in client_info.redirect_uris] == [
        'https://openwebui.example.com/oauth/clients/client-row-id/callback'
    ]
