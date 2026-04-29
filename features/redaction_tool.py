import streamlit as st
import fitz  # PyMuPDF

def redact_pdf(file, words_to_redact):
    doc = fitz.open(stream=file.read(), filetype="pdf")

    for page in doc:
        for word in words_to_redact:
            text_instances = page.search_for(word)
            for inst in text_instances:
                page.add_redact_annot(inst, fill=(0, 0, 0))
        page.apply_redactions()

    output = doc.write()
    return output


def render():
    st.markdown("## 🔒 PDF Redaction Tool")

    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

    words = st.text_input("Enter words to redact (comma separated)")

    if st.button("Redact PDF"):
        if not uploaded_file:
            st.warning("Please upload a PDF file.")
            return

        if not words:
            st.warning("Enter at least one word to redact.")
            return

        word_list = [w.strip() for w in words.split(",")]

        with st.spinner("Redacting PDF..."):
            redacted_pdf = redact_pdf(uploaded_file, word_list)

        st.success("PDF redacted successfully!")

        st.download_button(
            label="Download Redacted PDF",
            data=redacted_pdf,
            file_name="redacted.pdf",
            mime="application/pdf"
        )