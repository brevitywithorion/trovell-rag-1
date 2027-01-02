from trovell import smart_chunker
from trovell.smart_chunker import chunk_default
from trovell.universal_parser import ParsedElement


def _elements(text="The quick brown fox jumps over the lazy dog. Café 日本語. "):
    return [ParsedElement(type="paragraph", text=text * 80, page=1)]


def test_chunk_default_ids_are_repeatable():
    first = chunk_default(_elements(), "doc-1", "x.txt")
    second = chunk_default(_elements(), "doc-1", "x.txt")
    ids = [c.chunk_id for c in first]
    assert len(ids) > 1
    assert len(set(ids)) == len(ids)
    assert ids == [c.chunk_id for c in second]


def test_chunk_default_ids_fail_to_repeat_without_assignment(monkeypatch):
    monkeypatch.setattr(smart_chunker, "_assign_deterministic_ids", lambda chunks, doc_id, strategy: chunks)
    first = chunk_default(_elements(), "doc-1", "x.txt")
    second = chunk_default(_elements(), "doc-1", "x.txt")
    assert {c.chunk_id for c in first}.isdisjoint({c.chunk_id for c in second})


def test_chunk_default_preserves_content():
    elements = _elements()
    expected = smart_chunker._chunk_structure_aware(
        elements, "doc-1", "x.txt", smart_chunker.DEFAULT_CHUNK_CONFIG
    )
    expected_texts = [(c.text, c.char_span, c.content_hash) for c in expected]
    actual = chunk_default(_elements(), "doc-1", "x.txt")
    assert [(c.text, c.char_span, c.content_hash) for c in actual] == expected_texts
    assert all(c.chunking_strategy == smart_chunker.DEFAULT_CHUNK_CONFIG.strategy for c in actual)


def test_chunk_default_ids_differ_between_documents_and_content():
    original = {c.chunk_id for c in chunk_default(_elements(), "doc-1", "x.txt")}
    other_doc = {c.chunk_id for c in chunk_default(_elements(), "doc-2", "x.txt")}
    other_text = {c.chunk_id for c in chunk_default(_elements("A different document. "), "doc-1", "x.txt")}
    assert original.isdisjoint(other_doc)
    assert original.isdisjoint(other_text)


def test_chunk_default_empty_input():
    assert chunk_default([], "doc-1", "x.txt") == []
