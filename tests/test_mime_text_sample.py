"""looks_like_text inspects only a leading 64 KB sample (issue #88)."""
from __future__ import annotations

import trovell.mime as mime
from trovell.mime import looks_like_text

LIMIT = 64 * 1024


def _reference(content: bytes) -> bool:
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return not any(
        (ch < " " or ch == "\x7f") and ch not in mime._TEXT_WHITESPACE
        for ch in text
    )


def test_large_upload_decodes_at_most_64kb(monkeypatch):
    decoded = []

    class Spy:
        def __init__(self, data):
            self.data = data

        def __len__(self):
            return len(self.data)

        def __getitem__(self, item):
            return Spy(self.data[item])

        def decode(self, *args, **kwargs):
            decoded.append(len(self.data))
            return self.data.decode(*args, **kwargs)

    assert looks_like_text(Spy(b"a" * (5 * 1024 * 1024))) is True
    assert decoded and max(decoded) <= LIMIT + 3


def test_matches_reference_for_small_samples():
    samples = [
        b"", b"hello world\n", "caf\u00e9 \u65e5\u672c\u8a9e".encode(),
        b"tab\tok\r\n", b"bad\x00byte", b"del\x7f", b"\xff\xfe",
        b"abc\xe2\x82", "\U0001F600".encode(), b"\x0b\x0c",
    ]
    for s in samples:
        assert looks_like_text(s) is _reference(s), s


def test_multibyte_character_split_at_boundary_stays_text():
    for ch in ("\u00e9", "\u65e5", "\U0001F600"):
        raw = ch.encode()
        for cut in range(1, len(raw)):
            content = b"a" * (LIMIT - cut) + raw + b"b" * 100
            assert looks_like_text(content) is True, (ch, cut)


def test_invalid_continuation_after_boundary_is_binary():
    content = b"a" * (LIMIT - 1) + b"\xe2(" + b"b" * 10
    assert _reference(content) is False
    assert looks_like_text(content) is False


def test_truncated_character_at_end_of_short_input_is_binary():
    assert looks_like_text(b"abc\xe2\x82") is False
