import streamlit as st
import fitz  # PyMuPDF

def replicate_pdf(file, copies=2):
    original = fitz.open(stream=file.read(), filetype="pdf")
    new_pdf = fitz.open()

    for _ in range(copies):
        for page in original:
            new_pdf.insert_pdf(original, from_page=page.number, to_page=page.number)

    output = new_pdf.write()
    return output


def render():
    st.markdown("## 📄 PDF Replicator")

    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

    copies = st.number_input("Number of copies", min_value=1, max_value=10, value=2)

    if st.button("Replicate PDF"):
        if not uploaded_file:
            st.warning("Please upload a PDF file.")
            return

        with st.spinner("Replicating PDF..."):
            replicated_pdf = replicate_pdf(uploaded_file, copies)

        st.success("PDF replicated successfully!")

        st.download_button(
            label="Download Replicated PDF",
            data=replicated_pdf,
            file_name="replicated.pdf",
            mime="application/pdf"
        )