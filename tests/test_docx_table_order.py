"""DOCX tables are emitted in document order (issue #116)."""
from __future__ import annotations

import io

import docx

from trovell.universal_parser import UniversalParser

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _build() -> bytes:
    d = docx.Document()
    d.add_heading("Intro", level=1)
    d.add_paragraph("Intro paragraph.")
    d.add_heading("Results", level=1)
    t = d.add_table(rows=2, cols=2)
    t.cell(0, 0).text = "Crop"
    t.cell(0, 1).text = "Yield"
    t.cell(1, 0).text = "Wheat"
    t.cell(1, 1).text = "42"
    d.add_heading("Appendix", level=1)
    d.add_paragraph("Appendix paragraph.")
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def test_mid_document_table_keeps_its_section_and_position():
    elements = UniversalParser().parse(_build(), "doc.docx", DOCX_MIME)
    kinds = [(el.type, el.text.split("\n")[0]) for el in elements]
    table_idx = next(i for i, el in enumerate(elements) if el.type == "table")
    texts = [el.text for el in elements]
    assert texts.index("Results") < table_idx < texts.index("Appendix"), kinds
    table = elements[table_idx]
    assert "Wheat" in table.text
    assert table.section_path[-1] == "Results", table.section_path


def test_document_without_tables_is_unchanged():
    d = docx.Document()
    d.add_heading("Only", level=1)
    d.add_paragraph("Text.")
    buf = io.BytesIO()
    d.save(buf)
    elements = UniversalParser().parse(buf.getvalue(), "doc.docx", DOCX_MIME)
    assert [el.text for el in elements] == ["Only", "Text."]
