"""A PDF page that fails to parse is reported as skipped (issue #94)."""
from __future__ import annotations

import fitz

from trovell.universal_parser import UniversalParser


def _pdf(pages: int = 3) -> bytes:
    doc = fitz.open()
    for i in range(pages):
        page = doc.new_page()
        page.insert_text((72, 72), f"Page {i + 1} body text about rainfall and crops.")
    data = doc.tobytes()
    doc.close()
    return data


def test_failed_page_is_skipped_not_indexed(monkeypatch):
    parser = UniversalParser()
    original = parser._parse_pdf_page

    def flaky(page, page_num, *args, **kwargs):
        if page_num == 2:
            raise RuntimeError("boom")
        return original(page, page_num, *args, **kwargs)

    monkeypatch.setattr(parser, "_parse_pdf_page", flaky)
    elements = parser.parse(_pdf(), "doc.pdf", "application/pdf")

    assert not any("could not be parsed" in (el.text or "") for el in elements)
    assert not any(el.page == 2 for el in elements)
    assert any(el.page == 1 for el in elements)
    assert any(el.page == 3 for el in elements)
    assert parser.last_parse_skipped.get("page_parse_failed") == 1


def test_good_pdf_reports_no_failed_pages():
    parser = UniversalParser()
    elements = parser.parse(_pdf(), "doc.pdf", "application/pdf")
    assert elements
    assert "page_parse_failed" not in parser.last_parse_skipped
