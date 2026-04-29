# ─── ErnAd DocuMind AI — Translation Utilities ───────────────────────────────

from deep_translator import GoogleTranslator
from config.settings import LANGUAGES


def translate_text(text: str, target_lang: str) -> str:
    """Translate text into the target language in safe chunks."""
    try:
        code = LANGUAGES.get(target_lang, "fr")
        chunks = [text[i:i+4500] for i in range(0, len(text), 4500)]
        translated = []
        for chunk in chunks:
            if chunk.strip():
                result = GoogleTranslator(source="auto", target=code).translate(chunk)
                translated.append(result)
        return "\n".join(translated)
    except Exception as e:
        return f"Translation error: {str(e)}"