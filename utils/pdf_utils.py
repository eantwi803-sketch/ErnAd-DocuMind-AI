# ─── ErnAd DocuMind AI — PDF Utilities ───────────────────────────────────────

import fitz  # PyMuPDF
from fpdf import FPDF
import io

def read_pdf_text(file) -> str:
    """Extract all text from an uploaded PDF file."""
    try:
        pdf_bytes = file.read()
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        return text.strip()
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

def text_to_pdf(text: str, title: str = "") -> bytes:
    pdf = FPDF()
    pdf.set_margins(20, 20, 20)
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    page_width = pdf.w - 40

    def safe(t):
        return t.encode("latin-1", "replace").decode("latin-1")

    def write_safe(line, h=7):
        words = line.split(" ")
        current = ""
        for word in words:
            if len(word) > 60:
                word = word[:60]
            test = (current + " " + word).strip()
            if len(test) > 85:
                if current:
                    pdf.multi_cell(page_width, h, safe(current))
                current = word
            else:
                current = test
        if current:
            pdf.multi_cell(page_width, h, safe(current))

    if title:
        pdf.set_font("Helvetica", style="B", size=14)
        pdf.multi_cell(page_width, 12, safe(title[:80]), align="C")
        pdf.ln(4)

    pdf.set_font("Helvetica", size=11)
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            pdf.ln(3)
        elif line.startswith("==="):
            pdf.set_font("Helvetica", style="B", size=12)
            write_safe(line)
            pdf.set_font("Helvetica", size=11)
        else:
            write_safe(line)

    return bytes(pdf.output())

def merge_pdfs(files) -> bytes:
    """Merge multiple PDF files into one."""
    merged = fitz.open()
    for file in files:
        pdf_bytes = file.read()
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        merged.insert_pdf(doc)
    output = io.BytesIO()
    merged.save(output)
    return output.getvalue()

def redact_pdf_text(text: str, items_to_redact: list) -> str:
    """Replace sensitive items with [REDACTED]."""
    for item in items_to_redact:
        text = text.replace(item, "[REDACTED]")
    return text