from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Spacer, Table, TableStyle, Paragraph


REPO_ROOT = Path(__file__).resolve().parents[1]
output = REPO_ROOT / "examples" / "markitdown-mcp-test.pdf"
output.parent.mkdir(parents=True, exist_ok=True)

styles = getSampleStyleSheet()
doc = SimpleDocTemplate(
    str(output),
    pagesize=A4,
    rightMargin=22 * mm,
    leftMargin=22 * mm,
    topMargin=20 * mm,
    bottomMargin=20 * mm,
    title="MarkItDown MCP Verification",
)

story = [
    Paragraph("MarkItDown MCP Verification", styles["Title"]),
    Spacer(1, 8 * mm),
    Paragraph(
        "This PDF verifies that the local MarkItDown MCP server can extract structured document content.",
        styles["BodyText"],
    ),
    Spacer(1, 6 * mm),
]

data = [
    ["Check", "Expected result"],
    ["Server transport", "STDIO starts successfully"],
    ["Tool discovery", "convert_to_markdown is listed"],
    ["PDF conversion", "This table appears in Markdown"],
]
table = Table(data, colWidths=[55 * mm, 90 * mm])
table.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#8AA4B8")),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F4F7FA")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]
    )
)
story.append(table)
story.extend(
    [
        Spacer(1, 8 * mm),
        Paragraph("Verification token: MARKITDOWN_MCP_PDF_OK", styles["Heading2"]),
    ]
)

doc.build(story)
print(output)
