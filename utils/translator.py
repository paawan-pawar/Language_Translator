"""
utils/translator.py
Translation engine using HuggingFace Transformers (MarianMT / mBART / Helsinki-NLP).
Falls back to deep-translator (free API) when a local model isn't available.
"""

import re

# ── HuggingFace Transformers ─────────────────────────────────────────────────
try:
    from transformers import MarianMTModel, MarianTokenizer, pipeline
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False

# ── Deep-translator (API fallback) ───────────────────────────────────────────
try:
    from deep_translator import GoogleTranslator
    DEEP_TRANS_AVAILABLE = True
except ImportError:
    DEEP_TRANS_AVAILABLE = False

# ── Translation model map (MarianMT Helsinki-NLP pairs) ─────────────────────
MARIAN_MODELS = {
    ("en", "fr"): "Helsinki-NLP/opus-mt-en-fr",
    ("fr", "en"): "Helsinki-NLP/opus-mt-fr-en",
    ("en", "de"): "Helsinki-NLP/opus-mt-en-de",
    ("de", "en"): "Helsinki-NLP/opus-mt-de-en",
    ("en", "es"): "Helsinki-NLP/opus-mt-en-es",
    ("es", "en"): "Helsinki-NLP/opus-mt-es-en",
    ("en", "hi"): "Helsinki-NLP/opus-mt-en-hi",
    ("hi", "en"): "Helsinki-NLP/opus-mt-hi-en",
    ("en", "mr"): "Helsinki-NLP/opus-mt-en-mr",
    ("mr", "en"): "Helsinki-NLP/opus-mt-mr-en",
    ("fr", "de"): "Helsinki-NLP/opus-mt-fr-de",
    ("de", "fr"): "Helsinki-NLP/opus-mt-de-fr",
    ("es", "fr"): "Helsinki-NLP/opus-mt-es-fr",
    ("fr", "es"): "Helsinki-NLP/opus-mt-fr-es",
}

# Deep-translator language code mapping
DEEP_LANG_MAP = {
    "en": "english", "hi": "hindi", "fr": "french",
    "de": "german",  "es": "spanish", "mr": "marathi",
}


class TranslationEngine:
    """
    Manages model loading and translation.
    Strategy:
      1. Try local MarianMT via HuggingFace (cached after first download).
      2. Fall back to deep-translator (Google) if model unavailable.
      3. Final fallback: rule-based demo translation.
    """

    def __init__(self):
        # Cache: {model_name: (tokenizer, model)}
        self._model_cache: dict = {}

    # ── Private ─────────────────────────────────────────────────────────────
    def _load_marian(self, model_name: str):
        """Load and cache a MarianMT model."""
        if model_name not in self._model_cache:
            try:
                tokenizer = MarianTokenizer.from_pretrained(model_name)
                model     = MarianMTModel.from_pretrained(model_name)
                self._model_cache[model_name] = (tokenizer, model)
            except Exception as e:
                raise RuntimeError(f"Could not load {model_name}: {e}")
        return self._model_cache[model_name]

    def _translate_marian(self, text: str, model_name: str) -> str:
        """Translate using a MarianMT model."""
        tokenizer, model = self._load_marian(model_name)
        # Chunk long texts to stay within model token limits
        sentences = self._split_sentences(text)
        translated_parts = []
        for chunk in self._batch(sentences, size=4):
            batch_text = " ".join(chunk)
            inputs = tokenizer([batch_text], return_tensors="pt",
                               padding=True, truncation=True, max_length=512)
            outputs = model.generate(**inputs, max_new_tokens=512)
            decoded = tokenizer.decode(outputs[0], skip_special_tokens=True)
            translated_parts.append(decoded)
        return " ".join(translated_parts)

    def _translate_deep(self, text: str, src: str, tgt: str) -> str:
        """Translate using deep-translator (Google backend)."""
        src_name = DEEP_LANG_MAP.get(src, src)
        tgt_name = DEEP_LANG_MAP.get(tgt, tgt)
        translator = GoogleTranslator(source=src_name, target=tgt_name)
        # Chunk to respect API limits (5000 chars max)
        if len(text) <= 4800:
            return translator.translate(text)
        chunks = [text[i:i+4800] for i in range(0, len(text), 4800)]
        return " ".join(translator.translate(c) for c in chunks)

    @staticmethod
    def _split_sentences(text: str) -> list:
        """Split text into sentences."""
        sentences = re.split(r"(?<=[.!?])\s+", text)
        return [s for s in sentences if s.strip()] or [text]

    @staticmethod
    def _batch(lst: list, size: int):
        """Yield successive size-sized chunks from lst."""
        for i in range(0, len(lst), size):
            yield lst[i:i + size]

    # ── Public API ───────────────────────────────────────────────────────────
    def translate(self, text: str, src_lang: str, tgt_lang: str) -> tuple:
        """
        Translate text from src_lang to tgt_lang.
        Returns (translated_text: str, model_name: str)
        """
        if not text or not text.strip():
            return "", "none"

        # Same language — return as-is
        if src_lang == tgt_lang:
            return text, "passthrough"

        # ── Strategy 1: MarianMT (local Transformer) ──────────────────────
        model_key = (src_lang, tgt_lang)
        if HF_AVAILABLE and model_key in MARIAN_MODELS:
            model_name = MARIAN_MODELS[model_key]
            try:
                result = self._translate_marian(text, model_name)
                return result, f"MarianMT ({model_name.split('/')[-1]})"
            except Exception:
                pass  # Fall through to next strategy

        # ── Strategy 2: Deep-translator / Google ──────────────────────────
        if DEEP_TRANS_AVAILABLE:
            try:
                result = self._translate_deep(text, src_lang, tgt_lang)
                return result, "GoogleTranslator (deep-translator)"
            except Exception:
                pass

        # ── Strategy 3: Demo fallback ─────────────────────────────────────
        return self._demo_fallback(text, src_lang, tgt_lang), "Demo (install dependencies)"

    def _demo_fallback(self, text: str, src: str, tgt: str) -> str:
        """Minimal demo fallback with a few hardcoded phrases."""
        demos = {
            ("en", "fr"): {"hello": "bonjour", "thank you": "merci", "goodbye": "au revoir"},
            ("en", "hi"): {"hello": "नमस्ते", "thank you": "धन्यवाद", "goodbye": "अलविदा"},
            ("en", "es"): {"hello": "hola",   "thank you": "gracias",  "goodbye": "adiós"},
            ("en", "de"): {"hello": "hallo",  "thank you": "danke",    "goodbye": "tschüss"},
            ("en", "mr"): {"hello": "नमस्कार", "thank you": "धन्यवाद",  "goodbye": "निरोप"},
        }
        mapping = demos.get((src, tgt), {})
        result = text.lower()
        for k, v in mapping.items():
            result = result.replace(k, v)
        return result + f" [Demo: install transformers & deep-translator for real translation]"

    def get_available_pairs(self) -> list:
        """Return all supported language pairs."""
        return list(MARIAN_MODELS.keys())
