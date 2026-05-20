"""
utils/pdf_handler.py
Extract text from PDF and plain-text files.
"""

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False


class PDFHandler:
    def extract_text(self, file_obj) -> str:
        """Extract text from PDF or TXT uploaded file."""
        name = getattr(file_obj, "name", "")
        if name.endswith(".txt"):
            return file_obj.read().decode("utf-8", errors="ignore")

        # PDF extraction — try pdfplumber first, then PyPDF2
        if PDFPLUMBER_AVAILABLE:
            try:
                import pdfplumber, io
                with pdfplumber.open(io.BytesIO(file_obj.read())) as pdf:
                    return "\n".join(
                        page.extract_text() or "" for page in pdf.pages
                    )
            except Exception:
                pass

        if PYPDF2_AVAILABLE:
            try:
                import io
                reader = PyPDF2.PdfReader(io.BytesIO(file_obj.read()))
                return "\n".join(
                    page.extract_text() or "" for page in reader.pages
                )
            except Exception:
                pass

        return "[Install pdfplumber or PyPDF2 to extract PDF text]"
