"""
generate_sample_data.py
-----------------------
Converts existing .txt complaint files into .pdf and .docx formats so that the
multi-format ingestion pipeline can be exercised in full.

Run once before the main pipeline:
    python generate_sample_data.py

Produces:
    data/complaint_001.pdf   (reportlab)
    data/complaint_002.pdf   (reportlab)
    data/complaint_003.docx  (python-docx)
    data/complaint_004.docx  (python-docx)
"""

import sys
from pathlib import Path


def txt_to_pdf(txt_path: Path, pdf_path: Path) -> None:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.enums import TA_LEFT

    text = txt_path.read_text(encoding="utf-8")
    styles = getSampleStyleSheet()

    mono_style = ParagraphStyle(
        "Mono",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=9,
        leading=13,
        alignment=TA_LEFT,
    )

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    story = []
    for line in text.splitlines():
        safe_line = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        story.append(Paragraph(safe_line if safe_line.strip() else "&nbsp;", mono_style))
        story.append(Spacer(1, 1))

    doc.build(story)
    print(f"  Created PDF : {pdf_path.name}")


def txt_to_docx(txt_path: Path, docx_path: Path) -> None:
    from docx import Document
    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    text = txt_path.read_text(encoding="utf-8")
    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Courier New"
    style.font.size = Pt(10)

    for line in text.splitlines():
        para = doc.add_paragraph(line)
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        para.style = style

    doc.save(str(docx_path))
    print(f"  Created DOCX: {docx_path.name}")


def main() -> None:
    data_dir = Path("data")
    if not data_dir.exists():
        print("ERROR: 'data/' directory not found. Run from the project root.")
        sys.exit(1)

    print("Generating multi-format sample files in data/ ...\n")

    conversions = [
        (data_dir / "complaint_001.txt", "pdf"),
        (data_dir / "complaint_002.txt", "pdf"),
        (data_dir / "complaint_003.txt", "docx"),
        (data_dir / "complaint_004.txt", "docx"),
    ]

    for src, fmt in conversions:
        if not src.exists():
            print(f"  SKIP: {src.name} not found")
            continue

        dest = src.with_suffix(f".{fmt}")
        try:
            if fmt == "pdf":
                txt_to_pdf(src, dest)
            else:
                txt_to_docx(src, dest)
        except ImportError as exc:
            print(f"  ERROR: Missing dependency for {fmt} conversion – {exc}")
            print(f"         Install it with: pip install {'reportlab' if fmt == 'pdf' else 'python-docx'}")
        except Exception as exc:
            print(f"  ERROR converting {src.name}: {exc}")

    print("\nDone. Files in data/:")
    for f in sorted(data_dir.iterdir()):
        print(f"  {f.name}")


if __name__ == "__main__":
    main()
