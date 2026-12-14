"""
Convert the 3 architecture/setup Markdown files into clean, formatted PDFs using ReportLab.
"""

import os
import re
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, Preformatted
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

FILES = [
    ("1_FRONTEND_SETUP_AND_ARCHITECTURE.md", "1_FRONTEND_SETUP_AND_ARCHITECTURE.pdf"),
    ("2_DATABASE_LOCAL_AND_GLOBAL_SETUP.md", "2_DATABASE_LOCAL_AND_GLOBAL_SETUP.pdf"),
    ("3_BACKEND_SETUP_AND_ARCHITECTURE.md", "3_BACKEND_SETUP_AND_ARCHITECTURE.pdf"),
]

def md_inline_to_rl(text: str) -> str:
    """Escape XML and convert basic inline markdown (**bold**, `code`) to ReportLab tags."""
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+?)`", r'<font name="Courier" color="#102C57">\1</font>', text)
    return text

def build_pdf_from_md(md_path: str, pdf_path: str):
    with open(md_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        rightMargin=42,
        leftMargin=42,
        topMargin=42,
        bottomMargin=42,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleCustom", parent=styles["Heading1"],
        fontName="Helvetica-Bold", fontSize=17, leading=21,
        textColor=colors.HexColor("#102C57"), spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "SubtitleCustom", parent=styles["Heading2"],
        fontName="Helvetica-Bold", fontSize=11, leading=14,
        textColor=colors.HexColor("#0070C0"), spaceAfter=8
    )
    h2_style = ParagraphStyle(
        "H2Custom", parent=styles["Heading2"],
        fontName="Helvetica-Bold", fontSize=13, leading=16,
        textColor=colors.HexColor("#102C57"), spaceBefore=12, spaceAfter=4, keepWithNext=True
    )
    h3_style = ParagraphStyle(
        "H3Custom", parent=styles["Heading3"],
        fontName="Helvetica-Bold", fontSize=10.5, leading=14,
        textColor=colors.HexColor("#0070C0"), spaceBefore=8, spaceAfter=3, keepWithNext=True
    )
    body_style = ParagraphStyle(
        "BodyCustom", parent=styles["Normal"],
        fontName="Helvetica", fontSize=9.5, leading=13,
        textColor=colors.HexColor("#222222"), spaceAfter=4
    )
    bullet_style = ParagraphStyle(
        "BulletCustom", parent=body_style,
        leftIndent=14, spaceAfter=3
    )
    code_style = ParagraphStyle(
        "CodeCustom", parent=styles["Code"],
        fontName="Courier", fontSize=8, leading=10.5,
        textColor=colors.HexColor("#1A1A1A"),
        backColor=colors.HexColor("#F4F6F9"),
        leftIndent=8, rightIndent=8, spaceBefore=4, spaceAfter=6
    )
    tbl_hdr_style = ParagraphStyle(
        "TblHdr", parent=styles["Normal"],
        fontName="Helvetica-Bold", fontSize=8.5, leading=10.5,
        textColor=colors.white
    )
    tbl_cell_style = ParagraphStyle(
        "TblCell", parent=styles["Normal"],
        fontName="Helvetica", fontSize=8, leading=10.5,
        textColor=colors.HexColor("#222222")
    )

    story = []
    i = 0
    in_code = False
    code_buf = []
    seen_title = False

    while i < len(lines):
        line = lines[i]

        # Code block handling
        if line.strip().startswith("```"):
            if not in_code:
                in_code = True
                code_buf = []
            else:
                in_code = False
                story.append(Preformatted("\n".join(code_buf), code_style))
            i += 1
            continue

        if in_code:
            code_buf.append(line)
            i += 1
            continue

        stripped = line.strip()

        if not stripped:
            story.append(Spacer(1, 3))
            i += 1
            continue

        if stripped == "---":
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#D0DCE8"), spaceBefore=4, spaceAfter=6))
            i += 1
            continue

        # Markdown table handling
        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            table_rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row_str = lines[i].strip().strip("|")
                cells = [c.strip() for c in row_str.split("|")]
                # Skip separator row (e.g. :---)
                if not all(re.match(r"^:?-{2,}:?$", c) for c in cells if c):
                    table_rows.append(cells)
                i += 1

            if table_rows:
                num_cols = max(len(r) for r in table_rows)
                avail_width = 528.0
                col_w = [avail_width / num_cols] * num_cols
                rl_rows = []
                for r_idx, r in enumerate(table_rows):
                    padded = r + [""] * (num_cols - len(r))
                    st = tbl_hdr_style if r_idx == 0 else tbl_cell_style
                    rl_rows.append([Paragraph(md_inline_to_rl(c), st) for c in padded])

                t = Table(rl_rows, colWidths=col_w, repeatRows=1)
                t.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#102C57")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F6F9FC")]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D0DCE8")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ]))
                story.append(t)
                story.append(Spacer(1, 6))
            continue

        # Headings
        if stripped.startswith("# "):
            story.append(Paragraph(md_inline_to_rl(stripped[2:]), title_style))
            seen_title = True
        elif stripped.startswith("## "):
            if seen_title and len(story) <= 2:
                story.append(Paragraph(md_inline_to_rl(stripped[3:]), subtitle_style))
            else:
                story.append(Paragraph(md_inline_to_rl(stripped[3:]), h2_style))
        elif stripped.startswith("### "):
            story.append(Paragraph(md_inline_to_rl(stripped[4:]), h3_style))
        elif stripped.startswith("- ") or stripped.startswith("* "):
            story.append(Paragraph("• " + md_inline_to_rl(stripped[2:]), bullet_style))
        elif re.match(r"^\d+\.\s+", stripped):
            story.append(Paragraph(md_inline_to_rl(stripped), bullet_style))
        else:
            story.append(Paragraph(md_inline_to_rl(stripped), body_style))

        i += 1

    doc.build(story)
    print(f"[Success] Generated {pdf_path}")

if __name__ == "__main__":
    for md_f, pdf_f in FILES:
        if os.path.exists(md_f):
            build_pdf_from_md(md_f, pdf_f)
        else:
            print(f"[Warning] Missing {md_f}")
