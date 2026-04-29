import streamlit as st
from utils.pdf_utils import merge_pdfs

def render():
    st.markdown("<div class='section-header'>⬢ Merge PDFs</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Upload multiple PDF files and combine them into one document</div>", unsafe_allow_html=True)

    pdf_files = st.file_uploader(
        "Upload PDF Files to Merge",
        type=["pdf"],
        accept_multiple_files=True
    )

    if pdf_files:
        st.info(f"📄 {len(pdf_files)} file(s) uploaded: {', '.join([f.name for f in pdf_files])}")

    if st.button("⬢ Merge PDFs"):
        if not pdf_files or len(pdf_files) < 2:
            st.warning("Please upload at least 2 PDF files to merge.")
            return
        with st.spinner(f"Merging {len(pdf_files)} PDF files..."):
            merged_bytes = merge_pdfs(pdf_files)
            if merged_bytes:
                st.success(f"✅ Successfully merged {len(pdf_files)} PDFs!")
                st.download_button(
                    label="⬇ Download Merged PDF",
                    data=merged_bytes,
                    file_name="ernad_merged.pdf",
                    mime="application/pdf"
                )
            else:
                st.error("Merge failed. Please check your files and try again.")