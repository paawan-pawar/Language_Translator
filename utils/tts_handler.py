"""
utils/tts_handler.py
Text-to-Speech using gTTS (Google Text-to-Speech).
Returns an in-memory audio buffer compatible with st.audio().
"""

import io

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

# Map language codes to gTTS-supported codes
GTTS_LANG_MAP = {
    "en": "en", "hi": "hi", "fr": "fr",
    "de": "de", "es": "es", "mr": "mr",
}


class TTSHandler:
    """Converts text to speech audio bytes using gTTS."""

    def synthesize(self, text: str, lang_code: str = "en") -> bytes | None:
        """
        Convert text to MP3 audio bytes.
        Returns bytes on success, None on failure.
        """
        if not GTTS_AVAILABLE:
            return None
        if not text or not text.strip():
            return None

        gtts_code = GTTS_LANG_MAP.get(lang_code, "en")
        try:
            tts = gTTS(text=text[:500], lang=gtts_code, slow=False)
            buf = io.BytesIO()
            tts.write_to_fp(buf)
            buf.seek(0)
            return buf.read()
        except Exception:
            return None
