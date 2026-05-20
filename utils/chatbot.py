"""
utils/chatbot.py
AI assistant chatbot for translation help, language Q&A, and grammar tips.
"""

import random

# Intent → response templates
RESPONSES = {
    "greeting": [
        "Hello! I'm LinguaAI Assistant 🌐 I can help you translate text, explain grammar, or answer language questions!",
        "Hi there! Ask me anything about languages and translation.",
    ],
    "translate_help": [
        "To translate text, go to the **Translate** page, type your text, select source and target languages, then hit 🚀 Translate!",
        "Use the Translate page for quick translations. I support English, Hindi, French, German, Spanish, and Marathi.",
    ],
    "language_fact": [
        "Fun fact: There are about 7,000 languages spoken in the world! 🌍",
        "Hindi is spoken by over 600 million people, making it one of the most widely spoken languages.",
        "French is an official language in 29 countries!",
        "Marathi is one of India's 22 scheduled languages and is spoken by ~83 million people.",
    ],
    "grammar": [
        "Grammar tip: In French, adjectives usually come **after** the noun (e.g., *un livre rouge* = a red book).",
        "In Hindi, the verb typically comes at the **end** of the sentence (Subject-Object-Verb order).",
        "Spanish has two forms of 'to be': *ser* (permanent states) and *estar* (temporary states).",
    ],
    "model_info": [
        "I use **MarianMT** (Helsinki-NLP) Transformer models from HuggingFace for translations. For unsupported pairs, I fall back to Google Translator via deep-translator.",
        "The NLP pipeline includes: tokenization, text normalization, language detection (langdetect), grammar correction, and MarianMT/mBART translation.",
    ],
    "default": [
        "I'm not sure about that, but I'm great at language translation! Try asking me about a specific language or translation.",
        "Interesting question! I specialize in NLP and translation. Try: 'How do I translate to French?' or 'Tell me a language fact!'",
    ],
}

KEYWORDS = {
    "greeting":     ["hello", "hi", "hey", "greet", "good morning", "good evening"],
    "translate_help": ["how to translate", "help translate", "translate", "translation"],
    "language_fact": ["fact", "interesting", "tell me about", "language", "speak", "spoken"],
    "grammar":      ["grammar", "rule", "tip", "sentence", "verb", "noun", "adjective"],
    "model_info":   ["model", "ai", "nlp", "transformer", "marian", "mbart", "huggingface"],
}


class ChatbotAssistant:
    """Rule-based chatbot that assists users with translation and language Q&A."""

    def respond(self, user_input: str,
                engine=None, nlp_proc=None) -> str:
        """
        Generate a response to user_input.
        If user asks to translate something inline, use the engine.
        """
        text = user_input.lower().strip()

        # Check for inline translate request: "translate 'hello' to French"
        import re
        m = re.search(
            r"translate\s+['\"]?(.+?)['\"]?\s+(?:to|into)\s+(\w+)", text, re.I
        )
        if m and engine and nlp_proc:
            phrase = m.group(1).strip()
            lang_name = m.group(2).strip().capitalize()
            lang_map = {
                "French": "fr", "Hindi": "hi", "German": "de",
                "Spanish": "es", "Marathi": "mr", "English": "en",
            }
            tgt = lang_map.get(lang_name, "fr")
            src, conf = nlp_proc.detect_language(phrase)
            result, model = engine.translate(phrase, src, tgt)
            return (
                f"**'{phrase}'** in **{lang_name}** is: **{result}**\n\n"
                f"_(Detected source: {src.upper()}, Model: {model})_"
            )

        # Intent matching
        for intent, keywords in KEYWORDS.items():
            if any(kw in text for kw in keywords):
                return random.choice(RESPONSES[intent])

        return random.choice(RESPONSES["default"])
