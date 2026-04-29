import streamlit as st
from utils.ai_helper import ask_groq
from utils.pdf_utils import read_pdf_text
from utils.word_utils import text_to_word

def render():
    st.markdown("<div class='section-header'>◫ PDF → Word</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Upload a PDF and convert it into a clean, editable Word document</div>", unsafe_allow_html=True)

    pdf_file = st.file_uploader("Upload PDF File", type=["pdf"])

    if st.button("◫ Convert to Word"):
        if not pdf_file:
            st.warning("Please upload a PDF file first.")
            return
        with st.spinner("Reading and converting your PDF..."):
            raw_text = read_pdf_text(pdf_file)
            if not raw_text.strip():
                st.error("Could not extract text from this PDF. It may be scanned or image-based.")
                return
            cleaned = ask_groq(
                f"Reformat this extracted PDF text into a clean, well-structured Word document. Fix spacing, headings, and layout:\n\n{raw_text[:6000]}",
                system="You are a document formatting expert. Clean and restructure the text for a professional Word document. Preserve all important content."
            )
            if cleaned:
                word_bytes = text_to_word(cleaned, title=pdf_file.name.replace(".pdf", ""))
                st.success("✅ Word document ready!")
                st.download_button(
                    label="⬇ Download Word File",
                    data=word_bytes,
                    file_name=pdf_file.name.replace(".pdf", ".docx"),
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )