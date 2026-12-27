"""One CJK full stop must not disable Latin sentence splitting (issue #87)."""
from __future__ import annotations

from trovell.smart_chunker import _split_sentences

ENGLISH = " ".join(f"This is sentence number {i}." for i in range(1, 37))


def test_english_document_splits_without_cjk():
    assert len(_split_sentences(ENGLISH)) == 36


def test_one_cjk_full_stop_keeps_latin_splits():
    assert len(_split_sentences(ENGLISH + " \u3053\u308c\u306f\u3002")) == 36


def test_cjk_document_still_splits():
    parts = _split_sentences("\u3053\u308c\u306f\u6587\u3067\u3059\u3002\u305d\u308c\u306f\u5225\u3067\u3059\uff01\u3055\u3089\u306b\uff1f")
    assert len(parts) == 3


def test_mixed_document_splits_both_scripts():
    parts = _split_sentences("\u3053\u308c\u306f\u6587\u3067\u3059\u3002\u305d\u308c\u306f\u5225\u3067\u3059\uff01Next one. And two?")
    assert parts == ["\u3053\u308c\u306f\u6587\u3067\u3059\u3002", "\u305d\u308c\u306f\u5225\u3067\u3059\uff01", "Next one.", "And two?"]


def test_abbreviations_still_merge_with_cjk_present():
    parts = _split_sentences("Dr. Smith went home. Then he slept\u3002")
    assert parts == ["Dr. Smith went home.", "Then he slept\u3002"]
