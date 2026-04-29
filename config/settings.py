# ─── ErnAd DocuMind AI — App Configuration ───────────────────────────────────

APP_NAME = "ErnAd DocuMind AI"
APP_VERSION = "1.0.0"
APP_TAGLINE = "Your Global AI Document Intelligence Suite"

# ─── Groq Model ───────────────────────────────────────────────────────────────
GROQ_MODEL = "llama-3.3-70b-versatile"
MAX_TOKENS = 4000

# ─── Tier Limits ──────────────────────────────────────────────────────────────
FREE_DAILY_LIMIT = 10
PREMIUM_DAILY_LIMIT = 200

FREE_MERGE_LIMIT = 3
PREMIUM_MERGE_LIMIT = 50

# ─── Supported Languages ──────────────────────────────────────────────────────
LANGUAGES = {
    "French": "fr",
    "Spanish": "es",
    "Arabic": "ar",
    "Chinese": "zh-CN",
    "German": "de",
    "Portuguese": "pt",
    "Swahili": "sw",
    "Hindi": "hi",
    "Japanese": "ja",
    "Russian": "ru",
    "Twi": "ak",
    "Hausa": "ha",
    "Ewe": "ee",
    "Yoruba": "yo",
    "Igbo": "ig",
    "Amharic": "am",
}

FREE_LANGUAGES = ["French", "Spanish", "Arabic", "Twi"]
PREMIUM_LANGUAGES = list(LANGUAGES.keys())

# ─── Free vs Premium Features ─────────────────────────────────────────────────
FREE_FEATURES = [
    "text_to_excel",
    "pdf_to_word",
    "word_to_pdf",
    "merge_pdfs",
    "translate_pdf",
]

PREMIUM_FEATURES = [
    "replicate_pdf",
    "excel_to_pdf",
    "multi_doc_chat",
    "invoice_scanner",
    "contract_analyzer",
    "batch_processor",
    "chart_generator",
    "redaction_tool",
]

# ─── Pricing ──────────────────────────────────────────────────────────────────
FREE_PRICE = 0
PREMIUM_PRICE_MONTHLY = 9.99
PREMIUM_PRICE_YEARLY = 79.99

# ─── Branding ─────────────────────────────────────────────────────────────────
PRIMARY_COLOR = "#c8f560"
BACKGROUND_COLOR = "#080808"
SECONDARY_BG = "#111111"
TEXT_COLOR = "#e0e0e0"
MUTED_COLOR = "#666666"