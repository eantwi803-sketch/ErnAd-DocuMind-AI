import streamlit as st
import zipfile
import io
from utils.pdf_utils import read_pdf_text, text_to_pdf
from utils.word_utils import read_word, text_to_word
from utils.translate_utils import translate_text
from utils.ai_helper import ask_groq
from utils.excel_utils import csv_text_to_excel
from config.settings import PREMIUM_LANGUAGES

def render():
    st.markdown("<div class='section-header'>📦 Batch Processor</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Upload up to 50 files and apply one action to all of them automatically</div>", unsafe_allow_html=True)

    # ── Action Selector ──
    action = st.selectbox(
        "Choose what to do with all uploaded files",
        [
            "📄 Convert all PDFs → Word",
            "🖨️ Convert all Word → PDF",
            "🌍 Translate all PDFs",
            "📋 Summarize all documents",
            "📊 Extract all data → One Excel Sheet",
        ]
    )

    # ── Language selector if translating ──
    target_lang = None
    if "Translate" in action:
        target_lang = st.selectbox("Translate to", PREMIUM_LANGUAGES)

    # ── File uploader ──
    if "Word → PDF" in action:
        accepted = ["docx"]
        label = "Upload Word files (.docx)"
    elif "Excel" in action or "PDFs → Word" in action or "Translate" in action or "Summarize" in action:
        accepted = ["pdf"]
        label = "Upload PDF files"
    else:
        accepted = ["pdf", "docx"]
        label = label = "Upload"