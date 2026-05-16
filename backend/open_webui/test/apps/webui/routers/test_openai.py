from types import SimpleNamespace

import pytest

from open_webui.routers.openai import get_headers_and_cookies


@pytest.mark.asyncio
async def test_get_headers_and_cookies_adds_xai_affinity_header_from_chat_id():
    request = SimpleNamespace(cookies={}, state=SimpleNamespace(token=None))

    headers, cookies = await get_headers_and_cookies(
        request,
        'https://api.x.ai/v1',
        key='test-key',
        config={},
        metadata={'chat_id': 'chat-123'},
        user=None,
    )

    assert cookies == {}
    assert headers['Authorization'] == 'Bearer test-key'
    assert headers['x-grok-conv-id'] == 'chat-123'


@pytest.mark.asyncio
async def test_get_headers_and_cookies_preserves_explicit_xai_affinity_header():
    request = SimpleNamespace(cookies={}, state=SimpleNamespace(token=None))

    headers, _ = await get_headers_and_cookies(
        request,
        'https://api.x.ai/v1',
        key='test-key',
        config={'headers': {'x-grok-conv-id': 'configured-chat'}},
        metadata={'chat_id': 'chat-123'},
        user=None,
    )

    assert headers['x-grok-conv-id'] == 'configured-chat'


@pytest.mark.asyncio
async def test_get_headers_and_cookies_skips_xai_affinity_header_for_other_hosts():
    request = SimpleNamespace(cookies={}, state=SimpleNamespace(token=None))

    headers, _ = await get_headers_and_cookies(
        request,
        'https://api.openai.com/v1',
        key='test-key',
        config={},
        metadata={'chat_id': 'chat-123'},
        user=None,
    )

    assert 'x-grok-conv-id' not in headers
