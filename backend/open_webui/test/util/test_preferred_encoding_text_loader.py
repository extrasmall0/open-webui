from pathlib import Path

from collections import namedtuple

from open_webui.retrieval.loaders.main import PreferredEncodingTextLoader


FileEncoding = namedtuple('FileEncoding', ['encoding', 'confidence', 'language'])


def test_prefers_gb18030_before_gb2312(monkeypatch, tmp_path: Path):
    sample_path = tmp_path / 'sample.md'
    sample_path.write_bytes('𠮷，中文内容'.encode('gb18030'))

    monkeypatch.setattr(
        'open_webui.retrieval.loaders.main.detect_file_encodings',
        lambda _: [
            FileEncoding('GB2312', 0.99, 'Chinese'),
            FileEncoding('GB18030', 0.90, 'Chinese'),
        ],
    )

    docs = list(PreferredEncodingTextLoader(sample_path, autodetect_encoding=True).lazy_load())

    assert docs[0].page_content == '𠮷，中文内容'


def test_keeps_detected_order_when_not_gb_family(monkeypatch, tmp_path: Path):
    sample_path = tmp_path / 'sample.txt'
    sample_path.write_text('plain ascii', encoding='utf-8')

    monkeypatch.setattr(
        'open_webui.retrieval.loaders.main.detect_file_encodings',
        lambda _: [
            FileEncoding('utf-8', 0.99, ''),
            FileEncoding('ascii', 0.95, ''),
        ],
    )

    ordered = PreferredEncodingTextLoader._prioritize_detected_encodings(
        [
            FileEncoding('utf-8', 0.99, ''),
            FileEncoding('ascii', 0.95, ''),
        ]
    )

    assert ordered == ['utf-8', 'ascii']
