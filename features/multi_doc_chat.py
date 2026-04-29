import streamlit as st
from utils.ai_helper import ask_groq_chat
from utils.pdf_utils import read_pdf_text
from utils.word_utils import read_word
from utils.pdf_utils import text_to_pdf

def render():
    st.markdown("<div class='section-header'>💬 Multi-Doc Chat</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Upload multiple documents and have a real AI conversation with all of them at once</div>", unsafe_allow_html=True)

    # ── Initialize session state ──
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []
    if "doc_context" not in st.session_state:
        st.session_state.doc_context = ""
    if "doc_names" not in st.session_state:
        st.session_state.doc_names = []
    if "chat_ready" not in st.session_state:
        st.session_state.chat_ready = False

    # ════════════════════════════════════════
    # STEP 1 — Upload Documents
    # ════════════════════════════════════════
    st.markdown("### 📂 Step 1 — Upload Your Documents")

    uploaded_files = st.file_uploader(
        "Upload PDFs or Word documents (up to 10 files)",
        type=["pdf", "docx"],
        accept_multiple_files=True
    )

    if uploaded_files:
        if len(uploaded_files) > 10:
            st.warning("Maximum 10 files allowed. Only first 10 will be used.")
            uploaded_files = uploaded_files[:10]

        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown(f"**{len(uploaded_files)} document(s) uploaded:**")
            for f in uploaded_files:
                size_kb = round(f.size / 1024, 1)
                icon = "📄" if f.name.endswith(".pdf") else "📝"
                st.markdown(f"- {icon} {f.name} ({size_kb} KB)")
        with col2:
            if st.button("📖 Load Documents into AI", use_container_width=True):
                with st.spinner("Reading all documents..."):
                    all_text = ""
                    doc_names = []
                    failed = []

                    for f in uploaded_files:
                        try:
                            if f.name.endswith(".pdf"):
                                text = read_pdf_text(f)
                            else:
                                text = read_word(f)

                            if text.strip():
                                all_text += f"\n\n{'='*60}\nDOCUMENT: {f.name}\n{'='*60}\n{text[:4000]}\n"
                                doc_names.append(f.name)
                            else:
                                failed.append(f.name)
                        except Exception as e:
                            failed.append(f"{f.name} ({str(e)})")

                    if all_text.strip():
                        st.session_state.doc_context = all_text
                        st.session_state.doc_names = doc_names
                        st.session_state.chat_ready = True
                        st.session_state.chat_messages = []
                        st.success(f"✅ {len(doc_names)} document(s) loaded and ready to chat!")
                        if failed:
                            st.warning(f"⚠️ Could not read: {', '.join(failed)}")
                        st.rerun()
                    else:
                        st.error("Could not extract text from any of the uploaded files.")

    # ════════════════════════════════════════
    # STEP 2 — Chat Interface
    # ════════════════════════════════════════
    if st.session_state.chat_ready:
        st.markdown("---")
        st.markdown("### 💬 Step 2 — Chat With Your Documents")

        # ── Loaded docs display ──
        st.markdown(f"""
            <div style='background: #0f1a00; border: 1px solid #2a3a00;
                        border-radius: 10px; padding: 12px 16px; margin-bottom: 16px;'>
                <span style='color: #c8f560; font-size: 12px; font-weight: 700;'>
                    📚 LOADED DOCUMENTS
                </span><br>
                <span style='color: #888; font-size: 12px;'>
                    {" • ".join(st.session_state.doc_names)}
                </span>
            </div>
        """, unsafe_allow_html=True)

        # ── Quick starter questions ──
        if len(st.session_state.chat_messages) == 0:
            st.markdown("**💡 Quick Questions to Get Started:**")
            starter_questions = [
                "Summarize all documents in bullet points",
                "What are the key differences between these documents?",
                "What are the most important facts across all documents?",
                "List all names, dates, and numbers mentioned",
                "What conclusions can you draw from all these documents?",
            ]
            cols = st.columns(2)
            for i, question in enumerate(starter_questions):
                with cols[i % 2]:
                    if st.button(
                        f"💬 {question}",
                        key=f"starter_{i}",
                        use_container_width=True
                    ):
                        st.session_state.chat_messages.append({
                            "role": "user",
                            "content": question
                        })
                        with st.spinner("AI is thinking..."):
                            system = f"""You are a helpful document analysis assistant.
You have been given the following documents to analyze:

{st.session_state.doc_context}

Always base your answers on the content of these documents.
Be specific, accurate, and reference which document you are referring to.
If something is not in the documents, say so clearly."""

                            response = ask_groq_chat(
                                st.session_state.chat_messages,
                                system=system
                            )
                            st.session_state.chat_messages.append({
                                "role": "assistant",
                                "content": response
                            })
                        st.rerun()

        # ── Chat History ──
        st.markdown("---")
        chat_container = st.container()
        with chat_container:
            for message in st.session_state.chat_messages:
                if message["role"] == "user":
                    st.markdown(f"""
                        <div style='display: flex; justify-content: flex-end; margin: 8px 0;'>
                            <div style='background: #1a2a00; border: 1px solid #2a4000;
                                        border-radius: 12px 12px 2px 12px;
                                        padding: 12px 16px; max-width: 75%;
                                        font-size: 13px; color: #e0e0e0;'>
                                <span style='color: #c8f560; font-size: 10px;
                                             font-weight: 700; display: block;
                                             margin-bottom: 4px;'>YOU</span>
                                {message["content"]}
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                        <div style='display: flex; justify-content: flex-start; margin: 8px 0;'>
                            <div style='background: #111; border: 1px solid #222;
                                        border-radius: 12px 12px 12px 2px;
                                        padding: 12px 16px; max-width: 80%;
                                        font-size: 13px; color: #e0e0e0; line-height: 1.7;'>
                                <span style='color: #888; font-size: 10px;
                                             font-weight: 700; display: block;
                                             margin-bottom: 4px;'>◈ ERNAD DOCUMIND AI</span>
                                {message["content"].replace(chr(10), "<br>")}
                            </div>
                        </div>
                    """, unsafe_allow_html=True)

        # ── Chat Input ──
        st.markdown("<br>", unsafe_allow_html=True)
        col_input, col_send = st.columns([5, 1])
        with col_input:
            user_input = st.text_input(
                "Ask anything about your documents...",
                placeholder="E.g. What are the payment terms in these contracts?",
                label_visibility="collapsed",
                key="chat_input"
            )
        with col_send:
            send_clicked = st.button("Send ➤", use_container_width=True)

        if send_clicked and user_input.strip():
            st.session_state.chat_messages.append({
                "role": "user",
                "content": user_input
            })

            with st.spinner("AI is thinking..."):
                system = f"""You are a helpful document analysis assistant.
You have been given the following documents to analyze:

{st.session_state.doc_context}

Always base your answers only on the content of these documents.
Be specific, cite which document you are referencing.
If something is not mentioned in the documents, clearly say so."""

                # Keep last 10 messages for context
                recent_messages = st.session_state.chat_messages[-10:]

                response = ask_groq_chat(
                    recent_messages,
                    system=system
                )
                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "content": response
                })
            st.rerun()

        # ── Chat Actions ──
        if st.session_state.chat_messages:
            st.markdown("---")
            action_col1, action_col2, action_col3 = st.columns(3)

            with action_col1:
                if st.button("🗑️ Clear Chat History", use_container_width=True):
                    st.session_state.chat_messages = []
                    st.rerun()

            with action_col2:
                if st.button("📄 Export Chat as PDF", use_container_width=True):
                    chat_export = "ErnAd DocuMind AI — Document Chat Export\n"
                    chat_export += "="*55 + "\n\n"
                    chat_export += f"Documents analyzed: {', '.join(st.session_state.doc_names)}\n\n"
                    chat_export += "="*55 + "\nCONVERSATION\n" + "="*55 + "\n\n"
                    for msg in st.session_state.chat_messages:
                        role = "YOU" if msg["role"] == "user" else "ERNAD AI"
                        chat_export += f"{role}:\n{msg['content']}\n\n{'-'*40}\n\n"
                    pdf_bytes = text_to_pdf(
                        chat_export,
                        title="Document Chat Export"
                    )
                    st.download_button(
                        label="⬇ Download Chat PDF",
                        data=pdf_bytes,
                        file_name="ernad_chat_export.pdf",
                        mime="application/pdf",
                        key="download_chat"
                    )

            with action_col3:
                if st.button("🔄 Load New Documents", use_container_width=True):
                    st.session_state.chat_ready = False
                    st.session_state.chat_messages = []
                    st.session_state.doc_context = ""
                    st.session_state.doc_names = []
                    st.rerun()

    # ── Not loaded yet ──
    elif not uploaded_files:
        st.markdown("""
            <div style='text-align: center; padding: 60px 20px;
                        background: #0d0d0d; border: 1px dashed #222;
                        border-radius: 14px; margin-top: 20px;'>
                <div style='font-size: 48px; margin-bottom: 16px;'>💬</div>
                <div style='font-size: 16px; font-weight: 700;
                            color: #e0e0e0; margin-bottom: 8px;'>
                    Upload documents to start chatting
                </div>
                <div style='font-size: 13px; color: #555;'>
                    Support for PDF and Word files • Up to 10 documents at once
                </div>
            </div>
        """, unsafe_allow_html=True)