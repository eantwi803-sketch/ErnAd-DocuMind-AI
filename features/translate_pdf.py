import streamlit as st
from utils.pdf_utils import read_pdf_text, text_to_pdf
from utils.translate_utils import translate_text
from utils.ai_helper import ask_groq
from config.settings import FREE_LANGUAGES, PREMIUM_LANGUAGES

def render():
    st.markdown("<div class='section-header'>🌍 Translate PDF</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Upload a PDF and translate its content into any language including Twi, Hausa, and Ewe</div>", unsafe_allow_html=True)

    is_premium = st.session_state.get("user_tier") == "premium"
    available_langs = PREMIUM_LANGUAGES if is_premium else FREE_LANGUAGES

    if not is_premium:
        st.info("🆓 Free plan includes: French, Spanish, Arabic, Twi. Upgrade to Premium for 16 languages.")

    col1, col2 = st.columns(2)
    with col1:
        pdf_file = st.file_uploader("Upload PDF to Translate", type=["pdf"])
    with col2:
        target_lang = st.selectbox("Translate To", available_langs)

    also_summarize = st.checkbox("Also give me an AI summary after translation")

    if st.button("🌍 Translate Now"):
        if not pdf_file:
            st.warning("Please upload a PDF file first.")
            return
        with st.spinner(f"Reading PDF and translating to {target_lang}..."):
            raw_text = read_pdf_text(pdf_file)
            if not raw_text.strip():
                st.error("Could not extract text from this PDF.")
                return
            translated = translate_text(raw_text, target_lang)
            if translated:
                st.success(f"✅ Translated to {target_lang} successfully!")
                st.text_area("Translated Content Preview", translated[:2000], height=250)

                if also_summarize:
                    with st.spinner("Generating AI summary..."):
                        summary = ask_groq(
                            f"Summarize this translated document in 5 bullet points:\n\n{translated[:4000]}",
                            system="You are a document summarizer. Be concise and clear."
                        )
                        st.markdown("**📋 AI Summary:**")
                        st.info(summary)

                pdf_bytes = text_to_pdf(translated, title=f"Translated to {target_lang}")
                st.download_button(
                    label=f"⬇ Download Translated PDF ({target_lang})",
                    data=pdf_bytes,
                    file_name=f"ernad_translated_{target_lang}.pdf",
                    mime="application/pdf"
                )