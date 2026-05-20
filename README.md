# 🌐 LinguaAI — AI-Based Multilingual Language Translation System

> Final Year Major Project | Machine Learning & NLP | Built with Python, Streamlit, and HuggingFace Transformers

---

## 📌 Project Overview

LinguaAI is a professional AI-powered multilingual translation web application that translates text between 6 languages using state-of-the-art NLP and Transformer-based ML models. The system features an end-to-end NLP pipeline including language detection, text normalization, grammar correction, and neural machine translation.

---

## 🚀 Features

| Feature | Status |
|---|---|
| Text translation (6 languages) | ✅ |
| Auto language detection (langdetect) | ✅ |
| NLP preprocessing pipeline | ✅ |
| MarianMT / Helsinki-NLP Transformers | ✅ |
| Grammar correction | ✅ |
| Text-to-Speech (gTTS) | ✅ |
| Speech-to-Text (SpeechRecognition) | ✅ |
| PDF / document translation | ✅ |
| OCR image text extraction | ✅ |
| Download translated text | ✅ |
| Translation history (SQLite) | ✅ |
| Analytics dashboard | ✅ |
| AI chatbot assistant | ✅ |
| Dark mode UI | ✅ |

---

## 🌍 Supported Languages

- 🇬🇧 English
- 🇮🇳 Hindi
- 🇫🇷 French
- 🇩🇪 German
- 🇪🇸 Spanish
- 🇮🇳 Marathi

---

## 🗂️ Folder Structure

```
translator-app/
│
├── app.py                   # Main Streamlit application
├── requirements.txt         # Python dependencies
├── README.md                # This file
│
├── database/
│   ├── __init__.py
│   ├── db_manager.py        # SQLite CRUD operations
│   ├── schema.sql           # Database schema (reference)
│   └── translations.db      # Auto-created on first run
│
├── utils/
│   ├── __init__.py
│   ├── translator.py        # Translation engine (MarianMT + fallback)
│   ├── nlp_processor.py     # Tokenization, stopwords, lang detection
│   ├── tts_handler.py       # Text-to-Speech (gTTS)
│   ├── stt_handler.py       # Speech-to-Text (SpeechRecognition)
│   ├── pdf_handler.py       # PDF/TXT text extraction
│   ├── ocr_handler.py       # Image OCR (pytesseract)
│   ├── grammar_checker.py   # Grammar correction
│   └── chatbot.py           # AI assistant chatbot
│
├── assets/
│   ├── __init__.py
│   └── styles.py            # Custom CSS (dark theme)
│
├── models/                  # HuggingFace model cache directory
└── translations/            # Saved translation output files
```

---

## ⚙️ Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/your-username/lingua-ai.git
cd lingua-ai
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows
```

### 3. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 4. Install system dependencies

**Tesseract OCR** (for image text extraction):
```bash
# Ubuntu/Debian
sudo apt install tesseract-ocr

# macOS
brew install tesseract

# Windows: Download installer from
# https://github.com/UB-Mannheim/tesseract/wiki
```

**Java** (required for language-tool-python grammar checker):
```bash
# Ubuntu/Debian
sudo apt install default-jdk

# macOS
brew install openjdk
```

**FFmpeg** (for audio conversion):
```bash
sudo apt install ffmpeg     # Linux
brew install ffmpeg         # macOS
```

### 5. Run the application
```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501**

---

## 🤖 ML/NLP Architecture

```
Input Text
    │
    ▼
NLP Preprocessing
  ├── Text Normalization (unicode, lowercase, URL removal)
  ├── Tokenization (NLTK word_tokenize)
  └── Stopword Removal (optional)
    │
    ▼
Language Detection
  └── langdetect → (lang_code, confidence_score)
    │
    ▼
Grammar Correction
  └── language_tool_python → corrected text
    │
    ▼
Translation Engine
  ├── MarianMT (Helsinki-NLP) — Primary
  │   └── HuggingFace transformers pipeline
  └── GoogleTranslator (deep-translator) — Fallback
    │
    ▼
Output Translation
  ├── Display in UI
  ├── Text-to-Speech (gTTS)
  ├── Save to SQLite database
  └── Download as .txt file
```

### Transformer Models Used (MarianMT)

| Pair | Model |
|---|---|
| EN → FR | Helsinki-NLP/opus-mt-en-fr |
| EN → DE | Helsinki-NLP/opus-mt-en-de |
| EN → ES | Helsinki-NLP/opus-mt-en-es |
| EN → HI | Helsinki-NLP/opus-mt-en-hi |
| EN → MR | Helsinki-NLP/opus-mt-en-mr |
| FR → EN | Helsinki-NLP/opus-mt-fr-en |
| DE → EN | Helsinki-NLP/opus-mt-de-en |
| ES → EN | Helsinki-NLP/opus-mt-es-en |

> Models are downloaded automatically on first use and cached locally in the `models/` directory.

---

## 🗄️ Database Schema

### `users`
| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Auto-increment |
| username | TEXT | Unique username |
| email | TEXT | User email |
| created_at | TEXT | Timestamp |

### `translation_history`
| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Auto-increment |
| user_id | INTEGER FK | References users |
| src_lang | TEXT | Source language code |
| tgt_lang | TEXT | Target language code |
| src_text | TEXT | Original input text |
| translated_text | TEXT | Translation output |
| confidence | REAL | Language detection confidence |
| model | TEXT | Model used for translation |
| created_at | TEXT | Timestamp |

### `language_logs`
| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Auto-increment |
| pair | TEXT UNIQUE | Language pair (e.g. "en-fr") |
| count | INTEGER | Usage count |
| last_used | TEXT | Last used timestamp |

---

## ☁️ Deployment

### Deploy on Streamlit Cloud (Free)
1. Push code to GitHub
2. Go to https://share.streamlit.io
3. Connect your GitHub repository
4. Set **Main file path** to `app.py`
5. Click **Deploy**

> Note: Add a `packages.txt` file for system dependencies:
> ```
> tesseract-ocr
> ffmpeg
> ```

### Deploy on Heroku
```bash
# Install Heroku CLI, then:
heroku create lingua-ai-app
git push heroku main
```

### Deploy with Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y tesseract-ocr ffmpeg default-jdk
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

---

## 📚 Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.11 | Core language |
| Streamlit | Web application framework |
| HuggingFace Transformers | MarianMT NMT models |
| PyTorch | Deep learning backend |
| langdetect | Language detection |
| NLTK | NLP tokenization & stopwords |
| deep-translator | Translation API fallback |
| gTTS | Text-to-speech |
| SpeechRecognition | Speech-to-text |
| pdfplumber / PyPDF2 | PDF text extraction |
| pytesseract | OCR (image text) |
| language-tool-python | Grammar correction |
| SQLite | Translation history database |
| pandas | Data analytics |

---

## 👨‍💻 Author

Developed as a Final Year Major Project for **B.Tech / MCA in Computer Science**
Specialization: Machine Learning & Natural Language Processing

---

## 📄 License

This project is for academic use. Feel free to fork and extend!
=======
# language_translator_usingnlp
