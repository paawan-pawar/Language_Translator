"""
utils/ocr_handler.py
Extract text from images using Tesseract OCR via pytesseract.
"""

try:
    import pytesseract
    from PIL import Image
    import io
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False


class OCRHandler:
    def extract_text(self, image_file) -> str:
        """Run OCR on an uploaded image and return extracted text."""
        if not OCR_AVAILABLE:
            return "[Install pytesseract + Pillow and Tesseract binary for OCR]"
        try:
            from PIL import Image
            import io
            img = Image.open(io.BytesIO(image_file.read()))
            text = pytesseract.image_to_string(img)
            return text.strip() or "[No text detected in image]"
        except Exception as e:
            return f"[OCR error: {e}]"
