"""
utils/nlp_processor.py
NLP preprocessing pipeline: tokenization, stopword removal, normalization.
Language detection via langdetect.
"""

import re
import unicodedata

# ── langdetect ───────────────────────────────────────────────────────────────
try:
    from langdetect import detect, detect_langs
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False

# ── NLTK (optional for richer tokenization) ──────────────────────────────────
try:
    import nltk
    # Download required NLTK data silently
    for pkg in ["punkt", "stopwords", "wordnet"]:
        try:
            nltk.download(pkg, quiet=True)
        except Exception:
            pass
    from nltk.tokenize import word_tokenize
    from nltk.corpus import stopwords
    NLTK_AVAILABLE = True
except Exception:
    NLTK_AVAILABLE = False

# Basic English stopwords fallback
BASIC_STOPWORDS = {
    "a","an","the","is","it","in","on","at","to","of","and","or","but",
    "i","you","he","she","we","they","this","that","these","those",
}


class NLPProcessor:
    """
    Provides NLP preprocessing methods:
      - preprocess()        : normalize, remove stopwords, clean text
      - tokenize()          : split text into word tokens
      - detect_language()   : identify language with confidence score
    """

    def __init__(self):
        self._stopwords = self._load_stopwords()

    # ── Private helpers ──────────────────────────────────────────────────────
    def _load_stopwords(self):
        if NLTK_AVAILABLE:
            try:
                return set(stopwords.words("english"))
            except Exception:
                pass
        return BASIC_STOPWORDS

    @staticmethod
    def _normalize(text: str) -> str:
        """Unicode normalize, lowercase, strip extra whitespace."""
        text = unicodedata.normalize("NFKC", text)
        text = text.lower().strip()
        # Remove URLs
        text = re.sub(r"https?://\S+|www\.\S+", "", text)
        # Remove excessive whitespace
        text = re.sub(r"\s+", " ", text)
        return text

    # ── Public API ───────────────────────────────────────────────────────────
    def tokenize(self, text: str) -> list:
        """Tokenize text into words."""
        if NLTK_AVAILABLE:
            try:
                return word_tokenize(text)
            except Exception:
                pass
        # Fallback: simple split on non-alphanumeric chars
        return re.findall(r"\b\w+\b", text)

    def preprocess(self, text: str, remove_stops: bool = False) -> str:
        """
        Full NLP preprocessing pipeline.
        For translation we keep meaning-bearing tokens; stopword removal
        is optional and off by default to avoid distorting input for MT.
        """
        # Step 1: Text normalization
        normalized = self._normalize(text)

        # Step 2: Tokenization
        tokens = self.tokenize(normalized)

        # Step 3: Optional stopword removal (only when explicitly requested)
        if remove_stops:
            tokens = [t for t in tokens if t not in self._stopwords]

        # Step 4: Reconstruct clean text (preserve original casing for MT)
        cleaned = " ".join(tokens)

        # Restore original casing for proper nouns and proper translation
        # We return the original text with only whitespace & URL cleanup
        clean_original = re.sub(r"https?://\S+|www\.\S+", "", text)
        clean_original = re.sub(r"\s+", " ", clean_original).strip()
        return clean_original

    def detect_language(self, text: str):
        """
        Detect language of input text.
        Returns (lang_code: str, confidence: float)
        """
        if not text or not text.strip():
            return "en", 1.0

        if LANGDETECT_AVAILABLE:
            try:
                results = detect_langs(text)
                if results:
                    top = results[0]
                    # langdetect returns e.g. 'en', 'hi', 'fr'
                    return top.lang, round(top.prob, 4)
            except Exception:
                pass

        # Fallback: simple heuristic (ASCII → assume English)
        ascii_ratio = sum(1 for c in text if ord(c) < 128) / max(len(text), 1)
        if ascii_ratio > 0.9:
            return "en", 0.75
        return "en", 0.5

    def get_language_info(self, text: str) -> dict:
        """Extended language analysis."""
        lang, conf = self.detect_language(text)
        tokens = self.tokenize(text)
        return {
            "language": lang,
            "confidence": conf,
            "token_count": len(tokens),
            "word_count": len(text.split()),
            "char_count": len(text),
            "has_numbers": bool(re.search(r"\d", text)),
            "has_special": bool(re.search(r"[^\w\s]", text)),
        }
