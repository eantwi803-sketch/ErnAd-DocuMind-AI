import streamlit as st
from utils.word_utils import read_word
from utils.pdf_utils import text_to_pdf

def render():
    st.markdown("<div class='section-header'>◪ Word → PDF</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Upload a Word document and convert it into a clean PDF</div>", unsafe_allow_html=True)

    word_file = st.file_uploader("Upload Word File (.docx)", type=["docx"])

    if st.button("◪ Convert to PDF"):
        if not word_file:
            st.warning("Please upload a Word file first.")
            return
        with st.spinner("Converting your Word document to PDF..."):
            text = read_word(word_file)
            if not text.strip():
                st.error("Could not read content from this Word file.")
                return
            pdf_bytes = text_to_pdf(text, title=word_file.name.replace(".docx", ""))
            st.success("✅ PDF ready!")
            st.download_button(
                label="⬇ Download PDF",
                data=pdf_bytes,
                file_name=word_file.name.replace(".docx", ".pdf"),
                mime="application/pdf"
            )