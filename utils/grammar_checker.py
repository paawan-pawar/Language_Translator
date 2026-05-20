"""
utils/grammar_checker.py
Grammar correction before translation using language_tool_python or basic rules.
"""

try:
    import language_tool_python
    LTP_AVAILABLE = True
except ImportError:
    LTP_AVAILABLE = False

import re


class GrammarChecker:
    """
    Corrects grammar in input text before translation.
    Uses language_tool_python if available, else applies basic rules.
    """

    def __init__(self):
        self._tool = None
        if LTP_AVAILABLE:
            try:
                self._tool = language_tool_python.LanguageTool("en-US")
            except Exception:
                pass

    def correct(self, text: str) -> str:
        """Return grammar-corrected version of text."""
        if not text:
            return text

        if self._tool:
            try:
                matches = self._tool.check(text)
                corrected = language_tool_python.utils.correct(text, matches)
                return corrected
            except Exception:
                pass

        # Basic rule-based corrections
        return self._basic_correct(text)

    @staticmethod
    def _basic_correct(text: str) -> str:
        """Apply simple rule-based grammar fixes."""
        # Capitalize first letter of sentences
        sentences = re.split(r"(?<=[.!?])\s+", text)
        sentences = [s[0].upper() + s[1:] if s else s for s in sentences]
        text = " ".join(sentences)

        # Fix common issues
        text = re.sub(r"\bi\b", "I", text)
        text = re.sub(r"\s+([.,!?;:])", r"\1", text)
        text = re.sub(r"\s{2,}", " ", text)
        return text.strip()
