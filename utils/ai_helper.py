# ─── ErnAd DocuMind AI — Groq AI Helper ──────────────────────────────────────

import streamlit as st
from groq import Groq
from config.settings import GROQ_MODEL, MAX_TOKENS


def get_groq_client():
    return Groq(api_key=st.secrets["GROQ_API_KEY"])


def ask_groq(prompt: str, system: str = "You are a helpful document processing expert.") -> str:
    """Send a prompt to Groq and return the response text."""
    try:
        client = get_groq_client()
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            max_tokens=MAX_TOKENS,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"AI Error: {str(e)}")
        return ""


def ask_groq_chat(messages: list, system: str = "You are a helpful document assistant.") -> str:
    """For multi-turn conversations (used in Multi-Doc Chat feature)."""
    try:
        client = get_groq_client()
        full_messages = [{"role": "system", "content": system}] + messages
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            max_tokens=MAX_TOKENS,
            messages=full_messages,
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"AI Chat Error: {str(e)}")
        return ""


def summarize_document(text: str) -> str:
    return ask_groq(
        f"Summarize this document clearly and concisely:\n\n{text}",
        system="You are a professional document summarizer. Be clear, structured, and concise."
    )


def fix_document(text: str) -> str:
    return ask_groq(
        f"Fix grammar, formatting, and structure of this document:\n\n{text}",
        system="You are a professional editor. Fix all grammar, spelling, and formatting issues. Return clean, polished text."
    )


def compare_documents(doc1: str, doc2: str) -> str:
    return ask_groq(
        f"Compare these two documents in detail. List what changed, what was added, and what was removed:\n\nDOCUMENT 1:\n{doc1}\n\nDOCUMENT 2:\n{doc2}",
        system="You are a document comparison expert. Be precise and structured in your analysis."
    )