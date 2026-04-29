# ─── ErnAd DocuMind AI — Word Utilities ──────────────────────────────────────

from docx import Document
from docx.shared import Pt, RGBColor
import io


def read_word(file) -> str:
    """Extract all text from an uploaded Word document."""
    try:
        doc = Document(file)
        return "\n".join([para.text for para in doc.paragraphs])
    except Exception as e:
        return f"Error reading Word file: {str(e)}"


def text_to_word(text: str, title: str = "") -> bytes:
    """Convert plain text into a downloadable Word document."""
    doc = Document()

    if title:
        heading = doc.add_heading(title, level=0)
        heading.runs[0].font.color.rgb = RGBColor(0, 0, 0)

    for line in text.split("\n"):
        if line.startswith("==="):
            doc.add_heading(line.replace("=", "").strip(), level=1)
        elif line.startswith("**") and line.endswith("**"):
            para = doc.add_paragraph()
            run = para.add_run(line.replace("**", ""))
            run.bold = True
        elif line.strip() == "":
            doc.add_paragraph()
        else:
            doc.add_paragraph(line)

    output = io.BytesIO()
    doc.save(output)
    return output.getvalue()