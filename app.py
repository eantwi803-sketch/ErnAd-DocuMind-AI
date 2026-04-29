# ─── ErnAd DocuMind AI — Main Application ────────────────────────────────────

import streamlit as st
from config.settings import (
    APP_NAME, APP_VERSION, APP_TAGLINE,
    FREE_DAILY_LIMIT, PREMIUM_DAILY_LIMIT,
    FREE_FEATURES, PREMIUM_FEATURES,
    PRIMARY_COLOR, BACKGROUND_COLOR
)

# ─── 1. PAGE CONFIGURATION ────────────────────────────────────────────────────

st.set_page_config(
    page_title="ErnAd DocuMind AI",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── 2. CUSTOM CSS STYLING ────────────────────────────────────────────────────

st.markdown("""
    <style>
    /* ── Global ── */
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        background-color: #080808;
        color: #e0e0e0;
    }

    /* ── Hide default Streamlit elements ── */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background-color: #0d0d0d;
        border-right: 1px solid #1a1a1a;
    }

    /* ── Main content area ── */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 900px;
    }

    /* ── Buttons ── */
    .stButton > button {
        background-color: #c8f560;
        color: #000000;
        font-weight: 700;
        border: none;
        border-radius: 10px;
        padding: 10px 24px;
        font-family: 'DM Sans', sans-serif;
        transition: opacity 0.2s;
        width: 100%;
    }
    .stButton > button:hover {
        opacity: 0.85;
        color: #000000;
    }

    /* ── Text areas & inputs ── */
    .stTextArea textarea {
        background-color: #111111;
        color: #e0e0e0;
        border: 1px solid #2a2a2a;
        border-radius: 10px;
        font-family: 'DM Sans', sans-serif;
    }
    .stTextInput input {
        background-color: #111111;
        color: #e0e0e0;
        border: 1px solid #2a2a2a;
        border-radius: 10px;
    }

    /* ── File uploader ── */
    [data-testid="stFileUploader"] {
        background-color: #111111;
        border: 2px dashed #2a2a2a;
        border-radius: 12px;
        padding: 10px;
    }

    /* ── Select boxes ── */
    .stSelectbox div[data-baseweb="select"] {
        background-color: #111111;
        border-color: #2a2a2a;
        color: #e0e0e0;
    }

    /* ── Success / Info / Warning boxes ── */
    .stSuccess {
        background-color: #1a2a00;
        border: 1px solid #c8f560;
        border-radius: 8px;
    }
    .stInfo {
        background-color: #0d1a2a;
        border-radius: 8px;
    }
    .stWarning {
        background-color: #2a1a00;
        border-radius: 8px;
    }

    /* ── Tool cards ── */
    .tool-card {
        background: #111111;
        border: 1px solid #1a1a1a;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 16px;
        transition: border-color 0.2s;
    }
    .tool-card:hover {
        border-color: #c8f560;
    }

    /* ── Premium badge ── */
    .premium-badge {
        background: linear-gradient(135deg, #c8f560, #a0d040);
        color: #000;
        font-size: 10px;
        font-weight: 800;
        padding: 2px 8px;
        border-radius: 20px;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    /* ── Free badge ── */
    .free-badge {
        background: #1a1a1a;
        color: #888;
        font-size: 10px;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 20px;
        letter-spacing: 1px;
        text-transform: uppercase;
        border: 1px solid #333;
    }

    /* ── Section headers ── */
    .section-header {
        font-size: 22px;
        font-weight: 700;
        color: #e0e0e0;
        margin-bottom: 4px;
        letter-spacing: -0.5px;
    }
    .section-sub {
        font-size: 13px;
        color: #666;
        margin-bottom: 24px;
    }

    /* ── Divider ── */
    hr {
        border: none;
        border-top: 1px solid #1a1a1a;
        margin: 20px 0;
    }

    /* ── Download button ── */
    .stDownloadButton > button {
        background-color: #1a2a00;
        color: #c8f560;
        border: 1px solid #c8f560;
        border-radius: 10px;
        font-weight: 700;
        width: 100%;
    }
    .stDownloadButton > button:hover {
        background-color: #c8f560;
        color: #000;
    }

    /* ── Spinner ── */
    .stSpinner > div {
        border-top-color: #c8f560 !important;
    }

    /* ── Metric cards ── */
    [data-testid="stMetric"] {
        background-color: #111111;
        border: 1px solid #1a1a1a;
        border-radius: 12px;
        padding: 16px;
    }
    </style>
""", unsafe_allow_html=True)


# ─── 3. SESSION STATE INITIALIZATION ─────────────────────────────────────────

if "user_tier" not in st.session_state:
    st.session_state.user_tier = "free"  # "free" or "premium"

if "usage_count" not in st.session_state:
    st.session_state.usage_count = 0

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "active_tool" not in st.session_state:
    st.session_state.active_tool = "home"

if "processed_docs" not in st.session_state:
    st.session_state.processed_docs = []


# ─── 4. HELPER FUNCTIONS ──────────────────────────────────────────────────────

def is_premium():
    return st.session_state.user_tier == "premium"

def check_usage_limit():
    limit = PREMIUM_DAILY_LIMIT if is_premium() else FREE_DAILY_LIMIT
    return st.session_state.usage_count < limit

def increment_usage():
    st.session_state.usage_count += 1

def get_usage_display():
    limit = PREMIUM_DAILY_LIMIT if is_premium() else FREE_DAILY_LIMIT
    used = st.session_state.usage_count
    return used, limit

def show_upgrade_prompt():
    st.markdown("---")
    st.markdown("""
        <div style='background: linear-gradient(135deg, #1a2a00, #0f1a00);
                    border: 1px solid #c8f560; border-radius: 14px; padding: 24px; text-align: center;'>
            <div style='font-size: 28px; margin-bottom: 8px;'>💎</div>
            <div style='font-size: 18px; font-weight: 700; color: #c8f560; margin-bottom: 8px;'>
                Premium Feature
            </div>
            <div style='font-size: 13px; color: #888; margin-bottom: 16px;'>
                Upgrade to ErnAd DocuMind AI Premium to unlock this feature
                and get unlimited document processing.
            </div>
            <div style='font-size: 22px; font-weight: 800; color: #e0e0e0; margin-bottom: 4px;'>
                $9.99 / month
            </div>
            <div style='font-size: 11px; color: #555;'>or $79.99/year — save 33%</div>
        </div>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("⚡ Upgrade to Premium", key="upgrade_btn"):
        st.session_state.user_tier = "premium"
        st.success("✅ Premium activated! (Demo mode — integrate payment gateway for production)")
        st.rerun()

def show_limit_reached():
    used, limit = get_usage_display()
    st.warning(f"⚠️ Daily limit reached ({used}/{limit}). Upgrade to Premium for {PREMIUM_DAILY_LIMIT} uses/day.")
    show_upgrade_prompt()


# ─── 5. SIDEBAR ───────────────────────────────────────────────────────────────

with st.sidebar:

    # ── Logo & App Name ──
    st.markdown(f"""
        <div style='text-align: center; padding: 10px 0 20px 0;'>
            <div style='font-size: 36px;'>◈</div>
            <div style='font-size: 18px; font-weight: 800; letter-spacing: -0.5px;'>
                ErnAd <span style='color: #c8f560;'>DocuMind</span> AI
            </div>
            <div style='font-size: 10px; color: #555; letter-spacing: 1px; text-transform: uppercase; margin-top: 4px;'>
                {APP_TAGLINE}
            </div>
        </div>
    """, unsafe_allow_html=True)

    # ── Plan Badge ──
    if is_premium():
        st.markdown("""
            <div style='background: linear-gradient(135deg, #c8f560, #a0d040);
                        color: #000; text-align: center; border-radius: 8px;
                        padding: 6px; font-size: 11px; font-weight: 800;
                        letter-spacing: 1px; margin-bottom: 16px;'>
                💎 PREMIUM PLAN
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div style='background: #1a1a1a; color: #888; text-align: center;
                        border-radius: 8px; padding: 6px; font-size: 11px;
                        font-weight: 700; letter-spacing: 1px; margin-bottom: 16px;
                        border: 1px solid #2a2a2a;'>
                🆓 FREE PLAN
            </div>
        """, unsafe_allow_html=True)

    # ── Usage Meter ──
    used, limit = get_usage_display()
    st.markdown(f"""
        <div style='font-size: 11px; color: #555; margin-bottom: 4px;'>
            Daily Usage: {used} / {limit}
        </div>
    """, unsafe_allow_html=True)
    st.progress(min(used / limit, 1.0))
    st.markdown("<br>", unsafe_allow_html=True)

    # ── Navigation Menu ──
    st.markdown("<div style='font-size: 10px; color: #444; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 8px;'>🆓 Free Tools</div>", unsafe_allow_html=True)

    free_tools = [
        ("🏠", "Home", "home"),
        ("⬡", "Text → Excel", "text_to_excel"),
        ("◫", "PDF → Word", "pdf_to_word"),
        ("◪", "Word → PDF", "word_to_pdf"),
        ("⬢", "Merge PDFs", "merge_pdfs"),
        ("🌍", "Translate PDF", "translate_pdf"),
    ]

    for icon, label, key in free_tools:
        is_active = st.session_state.active_tool == key
        btn_style = "background: #1a2a00; border-left: 3px solid #c8f560;" if is_active else ""
        if st.button(f"{icon}  {label}", key=f"nav_{key}", use_container_width=True):
            st.session_state.active_tool = key
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div style='font-size: 10px; color: #444; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 8px;'>💎 Premium Tools</div>", unsafe_allow_html=True)

    premium_tools = [
        ("◈", "Replicate PDF", "replicate_pdf"),
        ("◧", "Excel → PDF", "excel_to_pdf"),
        ("💬", "Multi-Doc Chat", "multi_doc_chat"),
        ("🧾", "Invoice Scanner", "invoice_scanner"),
        ("⚖️", "Contract Analyzer", "contract_analyzer"),
        ("📦", "Batch Processor", "batch_processor"),
        ("📊", "Chart Generator", "chart_generator"),
        ("🔒", "Redaction Tool", "redaction_tool"),
    ]

    for icon, label, key in premium_tools:
        if st.button(f"{icon}  {label} {'💎' if not is_premium() else ''}", key=f"nav_{key}", use_container_width=True):
            st.session_state.active_tool = key
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Upgrade Button for Free Users ──
    if not is_premium():
        if st.button("⚡ Upgrade to Premium", key="sidebar_upgrade", use_container_width=True):
            st.session_state.user_tier = "premium"
            st.success("✅ Premium activated!")
            st.rerun()

    # ── Version ──
    st.markdown(f"""
        <div style='position: fixed; bottom: 20px; font-size: 10px; color: #333; text-align: center;'>
            ErnAd DocuMind AI v{APP_VERSION}
        </div>
    """, unsafe_allow_html=True)


# ─── 6. PAGE ROUTER ───────────────────────────────────────────────────────────

tool = st.session_state.active_tool

# ── HOME ──────────────────────────────────────────────────────────────────────
if tool == "home":
    st.markdown(f"""
        <div style='text-align: center; padding: 40px 0 20px 0;'>
            <div style='font-size: 56px;'>◈</div>
            <div style='font-size: 32px; font-weight: 800; letter-spacing: -1px; margin: 10px 0 6px 0;'>
                ErnAd <span style='color: #c8f560;'>DocuMind</span> AI
            </div>
            <div style='font-size: 15px; color: #666;'>{APP_TAGLINE}</div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Stats row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🛠️ Total Tools", "13")
    with col2:
        st.metric("🌍 Languages", "16")
    with col3:
        st.metric("📄 Docs Today", st.session_state.usage_count)
    with col4:
        st.metric("⚡ Plan", "Premium" if is_premium() else "Free")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 🆓 Free Tools")

    cols = st.columns(3)
    free_home = [
        ("⬡", "Text → Excel", "Turn any raw info into a structured Excel spreadsheet", "text_to_excel"),
        ("◫", "PDF → Word", "Extract and convert PDF content into editable Word format", "pdf_to_word"),
        ("◪", "Word → PDF", "Convert Word documents into clean, print-ready PDFs", "word_to_pdf"),
        ("⬢", "Merge PDFs", "Combine multiple PDF files into one unified document", "merge_pdfs"),
        ("🌍", "Translate PDF", "Read and translate PDF content into 16 languages", "translate_pdf"),
    ]

    for i, (icon, title, desc, key) in enumerate(free_home):
        with cols[i % 3]:
            st.markdown(f"""
                <div class='tool-card'>
                    <div style='font-size: 24px; margin-bottom: 8px;'>{icon}</div>
                    <div style='font-weight: 700; font-size: 14px; margin-bottom: 6px;'>{title}</div>
                    <div style='font-size: 12px; color: #666;'>{desc}</div>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("### 💎 Premium Tools")
    cols2 = st.columns(3)
    premium_home = [
        ("◈", "Replicate PDF", "Clone any PDF layout and fill it with new data"),
        ("◧", "Excel → PDF", "Generate a PDF document for every row in your spreadsheet"),
        ("💬", "Multi-Doc Chat", "Upload multiple docs and chat with them using AI"),
        ("🧾", "Invoice Scanner", "Scan receipts and invoices directly into Excel"),
        ("⚖️", "Contract Analyzer", "AI reads contracts and flags risky clauses"),
        ("📦", "Batch Processor", "Process up to 50 files at once automatically"),
        ("📊", "Chart Generator", "Turn data into beautiful charts with AI insights"),
        ("🔒", "Redaction Tool", "Auto-detect and redact sensitive information"),
    ]

    for i, (icon, title, desc) in enumerate(premium_home):
        with cols2[i % 3]:
            st.markdown(f"""
                <div class='tool-card' style='border-color: #1a2a00;'>
                    <div style='font-size: 24px; margin-bottom: 8px;'>{icon}</div>
                    <div style='font-weight: 700; font-size: 14px; margin-bottom: 6px;'>
                        {title} <span class='premium-badge'>PRO</span>
                    </div>
                    <div style='font-size: 12px; color: #666;'>{desc}</div>
                </div>
            """, unsafe_allow_html=True)

# ── FREE TOOLS ────────────────────────────────────────────────────────────────

elif tool == "text_to_excel":
    if not check_usage_limit():
        show_limit_reached()
    else:
        from features.text_to_excel import render
        render()
        increment_usage()

elif tool == "pdf_to_word":
    if not check_usage_limit():
        show_limit_reached()
    else:
        from features.pdf_to_word import render
        render()

elif tool == "word_to_pdf":
    if not check_usage_limit():
        show_limit_reached()
    else:
        from features.word_to_pdf import render
        render()

elif tool == "merge_pdfs":
    if not check_usage_limit():
        show_limit_reached()
    else:
        from features.merge_pdfs import render
        render()

elif tool == "translate_pdf":
    if not check_usage_limit():
        show_limit_reached()
    else:
        from features.translate_pdf import render
        render()

# ── PREMIUM TOOLS ─────────────────────────────────────────────────────────────

elif tool == "replicate_pdf":
    if not is_premium():
        show_upgrade_prompt()
    elif not check_usage_limit():
        show_limit_reached()
    else:
        from features.replicate_pdf import render
        render()

elif tool == "excel_to_pdf":
    if not is_premium():
        show_upgrade_prompt()
    elif not check_usage_limit():
        show_limit_reached()
    else:
        from features.excel_to_pdf import render
        render()

elif tool == "multi_doc_chat":
    if not is_premium():
        show_upgrade_prompt()
    elif not check_usage_limit():
        show_limit_reached()
    else:
        from features.multi_doc_chat import render
        render()

elif tool == "invoice_scanner":
    if not is_premium():
        show_upgrade_prompt()
    elif not check_usage_limit():
        show_limit_reached()
    else:
        from features.invoice_scanner import render
        render()

elif tool == "contract_analyzer":
    if not is_premium():
        show_upgrade_prompt()
    elif not check_usage_limit():
        show_limit_reached()
    else:
        from features.contract_analyzer import render
        render()

elif tool == "batch_processor":
    if not is_premium():
        show_upgrade_prompt()
    elif not check_usage_limit():
        show_limit_reached()
    else:
        from features.batch_processor import render
        render()

elif tool == "chart_generator":
    if not is_premium():
        show_upgrade_prompt()
    elif not check_usage_limit():
        show_limit_reached()
    else:
        from features.chart_generator import render
        render()

elif tool == "redaction_tool":
    if not is_premium():
        show_upgrade_prompt()
    elif not check_usage_limit():
        show_limit_reached()
    else:
        from features.redaction_tool import render
        render()