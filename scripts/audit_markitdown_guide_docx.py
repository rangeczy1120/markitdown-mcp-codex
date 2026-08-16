from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from docx import Document
from docx.oxml.ns import qn


REPO_ROOT = Path(__file__).resolve().parents[1]
DOCX = REPO_ROOT / "docs" / "MarkItDown-MCP-使用说明.docx"
SOURCE = REPO_ROOT / "docs" / "MarkItDown-MCP-使用说明.md"


def main():
    errors = []
    with ZipFile(DOCX) as zf:
        bad_member = zf.testzip()
        if bad_member:
            errors.append(f"Corrupt ZIP member: {bad_member}")
        names = set(zf.namelist())
        required = {
            "[Content_Types].xml",
            "word/document.xml",
            "word/styles.xml",
            "word/numbering.xml",
            "word/header1.xml",
            "word/footer1.xml",
        }
        missing = required - names
        if missing:
            errors.append(f"Missing OOXML parts: {sorted(missing)}")
        document_xml = ET.fromstring(zf.read("word/document.xml"))
        text_nodes = [n.text or "" for n in document_xml.iter(qn("w:t"))]
        visible_text = "\n".join(text_nodes)

    doc = Document(DOCX)
    if len(doc.sections) != 1:
        errors.append(f"Expected 1 section, found {len(doc.sections)}")
    section = doc.sections[0]
    expected = {
        "page_width": 8.5,
        "page_height": 11.0,
        "top_margin": 1.0,
        "bottom_margin": 1.0,
        "left_margin": 1.0,
        "right_margin": 1.0,
    }
    for attr, inches in expected.items():
        actual = getattr(section, attr).inches
        if abs(actual - inches) > 0.01:
            errors.append(f"{attr}: expected {inches}, got {actual}")

    source_lines = SOURCE.read_text(encoding="utf-8").splitlines()
    source_headings = [line[3:].strip() for line in source_lines if line.startswith("## ")]
    doc_h1 = [p.text.strip() for p in doc.paragraphs if p.style.name == "Heading 1"]
    body_h1 = [h for h in doc_h1 if h != "快速目录"]
    if body_h1 != source_headings:
        errors.append(f"Heading mismatch: source={len(source_headings)}, docx={len(body_h1)}")

    required_text = [
        "MarkItDown MCP 使用说明",
        "convert_to_markdown",
        "<USER_HOME>\\.codex\\config.toml",
        "MARKITDOWN_MCP_PDF_OK",
        "故障排查",
        "官方参考资料",
        "快速备忘",
    ]
    for text in required_text:
        if text not in visible_text:
            errors.append(f"Missing visible text: {text}")

    table_geometry_errors = []
    for t_idx, table in enumerate(doc.tables, start=1):
        tbl_pr = table._tbl.tblPr
        tbl_w = tbl_pr.find(qn("w:tblW"))
        tbl_ind = tbl_pr.find(qn("w:tblInd"))
        grid_cols = table._tbl.tblGrid.findall(qn("w:gridCol"))
        grid_widths = [int(c.get(qn("w:w"))) for c in grid_cols]
        if tbl_w is None or int(tbl_w.get(qn("w:w"))) != sum(grid_widths):
            table_geometry_errors.append(f"table {t_idx}: tblW/grid mismatch")
        if tbl_ind is None or int(tbl_ind.get(qn("w:w"))) != 120:
            table_geometry_errors.append(f"table {t_idx}: tblInd is not 120")
        for r_idx, row in enumerate(table.rows, start=1):
            if len(row.cells) != len(grid_widths):
                table_geometry_errors.append(f"table {t_idx} row {r_idx}: cell/grid count mismatch")
                continue
            for c_idx, cell in enumerate(row.cells):
                tc_w = cell._tc.get_or_add_tcPr().find(qn("w:tcW"))
                if tc_w is None or int(tc_w.get(qn("w:w"))) != grid_widths[c_idx]:
                    table_geometry_errors.append(f"table {t_idx} row {r_idx} col {c_idx + 1}: tcW mismatch")
    errors.extend(table_geometry_errors)

    numbered_paragraphs = 0
    for paragraph in doc.paragraphs:
        p_pr = paragraph._p.pPr
        if p_pr is not None and p_pr.find(qn("w:numPr")) is not None:
            numbered_paragraphs += 1
    if numbered_paragraphs == 0:
        errors.append("No real numbered/list paragraphs found")

    if "codex-file-citation" in visible_text or "turn14view" in visible_text:
        errors.append("Internal citation token leaked into document")

    print(f"DOCX={DOCX}")
    print(f"BYTES={DOCX.stat().st_size}")
    print(f"PARAGRAPHS={len(doc.paragraphs)}")
    print(f"TABLES={len(doc.tables)}")
    print(f"HEADING1_BODY={len(body_h1)}")
    print(f"REAL_LIST_PARAGRAPHS={numbered_paragraphs}")
    print(f"TABLE_GEOMETRY_ERRORS={len(table_geometry_errors)}")
    if errors:
        print("AUDIT=FAILED")
        for error in errors:
            print(f"ERROR={error}")
        raise SystemExit(1)
    print("AUDIT=PASSED")


if __name__ == "__main__":
    main()
