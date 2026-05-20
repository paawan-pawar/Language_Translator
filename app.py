"""
╔══════════════════════════════════════════════════════════════════════╗
║        LinguaAI — AI-Based Multilingual Language Translation         ║
║        Final Year Major Project: ML & NLP                           ║
║        Tech: Python · Streamlit · HuggingFace Transformers · SQLite ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import streamlit as st
import base64
import datetime
import os
import sys

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(__file__))

# ── Page Config (must be FIRST Streamlit call) ───────────────────────────────
st.set_page_config(
    page_title="LinguaAI — Multilingual Translator",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Import project modules ────────────────────────────────────────────────────
from database.db_manager import DatabaseManager
from utils.translator import TranslationEngine
from utils.nlp_processor import NLPProcessor
from utils.tts_handler import TTSHandler
from utils.stt_handler import STTHandler
from utils.pdf_handler import PDFHandler
from utils.ocr_handler import OCRHandler
from utils.grammar_checker import GrammarChecker
from utils.chatbot import ChatbotAssistant
from assets.styles import get_css

# ── Inject custom CSS ─────────────────────────────────────────────────────────
st.markdown(get_css(), unsafe_allow_html=True)

# ── Cached resource loaders ───────────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_engine():
    """Load translation engine (singleton)."""
    return TranslationEngine()

@st.cache_resource(show_spinner=False)
def load_nlp():
    """Load NLP processor (singleton)."""
    return NLPProcessor()

@st.cache_resource(show_spinner=False)
def load_db():
    """Initialize database (singleton)."""
    db = DatabaseManager()
    db.initialize_tables()
    return db

def init_session():
    """Initialize Streamlit session state defaults."""
    defaults = {
        "dark_mode":       True,
        "history":         [],
        "chat_messages":   [],
        "current_page":    "Translate",
        "user_id":         1,
        "username":        "Guest",
        "last_translation": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()

# ── Singletons ────────────────────────────────────────────────────────────────
db      = load_db()
engine  = load_engine()
nlp     = load_nlp()
tts     = TTSHandler()
stt     = STTHandler()
pdf_h   = PDFHandler()
ocr_h   = OCRHandler()
grammar = GrammarChecker()
chatbot = ChatbotAssistant()

# ── Language configuration ────────────────────────────────────────────────────
LANGUAGES = {
    "Auto-Detect": "auto",
    "English":     "en",
    "Hindi":       "hi",
    "French":      "fr",
    "German":      "de",
    "Spanish":     "es",
    "Marathi":     "mr",
}
LANG_FLAGS = {
    "en": "🇬🇧", "hi": "🇮🇳", "fr": "🇫🇷",
    "de": "🇩🇪", "es": "🇪🇸", "mr": "🇮🇳", "auto": "🌐",
}
LANG_NAMES = {v: k for k, v in LANGUAGES.items() if k != "Auto-Detect"}

# ════════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ════════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown('<div class="sidebar-logo">🌐 LinguaAI</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sidebar-tagline">Transformer NLP · Final Year Project</div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")

    # Navigation menu
    NAV_ITEMS = [
        ("🌐", "Translate"),
        ("🎙️", "Voice"),
        ("📄", "Document"),
        ("📋", "History"),
        ("📊", "Dashboard"),
        ("🤖", "Chatbot"),
    ]
    for icon, page_name in NAV_ITEMS:
        label = f"{icon}  {page_name}"
        if st.button(label, key=f"nav_{page_name}", use_container_width=True):
            st.session_state.current_page = page_name
            st.rerun()

    st.markdown("---")

    # Current active page indicator
    st.caption(f"📍 Current: **{st.session_state.current_page}**")

    st.markdown("---")

    # Stats mini-panel
    stats = db.get_statistics()
    st.markdown(f"""
    <div style="font-size:0.75rem; color:#8b949e; line-height:2">
    📊 <b style="color:#58a6ff">{stats['total']}</b> translations<br>
    🌍 <b style="color:#58a6ff">{stats['langs']}</b> languages used<br>
    📅 <b style="color:#58a6ff">{stats['today']}</b> today
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(
        '<div class="sidebar-footer">v1.0.0 · 2024<br>ML & NLP Final Year Project<br>Built with ❤️ using Streamlit</div>',
        unsafe_allow_html=True,
    )

# ── Utility: download link ────────────────────────────────────────────────────
def download_text(text: str, filename: str = "translation.txt"):
    """Render an HTML download anchor for a text string."""
    b64 = base64.b64encode(text.encode("utf-8")).decode()
    href = (
        f'<a href="data:file/txt;base64,{b64}" '
        f'download="{filename}" class="download-btn">⬇ Download Translation</a>'
    )
    st.markdown(href, unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════════
#  PAGE 1 — TRANSLATE
# ════════════════════════════════════════════════════════════════════════════════
def page_translate():
    st.markdown('<h1 class="page-title">🌐 Text Translation</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="page-sub">Real-time AI translation powered by MarianMT Transformers · NLP Pipeline · langdetect</p>',
        unsafe_allow_html=True,
    )

    # ── Language selector row ────────────────────────────────────────────────
    col_src, col_arrow, col_tgt = st.columns([5, 1, 5])
    with col_src:
        src_lang_name = st.selectbox(
            "Source Language", list(LANGUAGES.keys()), index=0, key="src_lang"
        )
        src_code = LANGUAGES[src_lang_name]
    with col_arrow:
        st.markdown('<div class="arrow-center">⇄</div>', unsafe_allow_html=True)
    with col_tgt:
        tgt_options = [k for k in LANGUAGES if k != "Auto-Detect"]
        tgt_lang_name = st.selectbox(
            "Target Language", tgt_options, index=1, key="tgt_lang"
        )
        tgt_code = LANGUAGES[tgt_lang_name]

    # ── Text areas ───────────────────────────────────────────────────────────
    col_in, col_out = st.columns(2)
    with col_in:
        st.markdown('<div class="card-label">📝 Input Text</div>', unsafe_allow_html=True)
        input_text = st.text_area(
            label="input",
            placeholder="Type or paste your text here…",
            height=230,
            key="input_text",
            label_visibility="collapsed",
        )
        c1, c2 = st.columns(2)
        c1.caption(f"Words: {len(input_text.split()) if input_text.strip() else 0}")
        grammar_fix = c2.checkbox("Auto Grammar Fix", value=True)

    with col_out:
        st.markdown('<div class="card-label">🔤 Translated Output</div>', unsafe_allow_html=True)
        output_area = st.empty()
        output_area.markdown(
            '<div class="translation-output" style="color:#8b949e;font-style:italic">'
            'Translation will appear here…</div>',
            unsafe_allow_html=True,
        )

    # ── Action buttons ───────────────────────────────────────────────────────
    b1, b2, b3, b4 = st.columns(4)
    translate_clicked = b1.button("🚀 Translate", use_container_width=True, type="primary")
    clear_clicked     = b2.button("🗑 Clear",     use_container_width=True)
    swap_clicked      = b3.button("🔄 Swap",      use_container_width=True)
    copy_clicked      = b4.button("📋 Copy",      use_container_width=True)

    if clear_clicked:
        st.session_state["input_text"] = ""
        st.rerun()

    if swap_clicked and st.session_state.last_translation:
        st.session_state["input_text"] = st.session_state.last_translation
        st.rerun()

    if copy_clicked and st.session_state.last_translation:
        # JavaScript clipboard copy
        escaped = st.session_state.last_translation.replace("`", "'")
        st.markdown(
            f"<script>navigator.clipboard.writeText(`{escaped}`);</script>",
            unsafe_allow_html=True,
        )
        st.toast("✅ Copied to clipboard!")

    # ── Translation logic ────────────────────────────────────────────────────
    if translate_clicked:
        if not input_text.strip():
            st.warning("⚠️ Please enter some text to translate.")
            return

        with st.spinner("🔄 Running NLP pipeline…"):

            # Step 1 — NLP Preprocessing (normalization, tokenization)
            processed = nlp.preprocess(input_text)

            # Step 2 — Language Detection
            if src_code == "auto":
                detected_code, confidence = nlp.detect_language(input_text)
            else:
                detected_code, confidence = src_code, 1.0

            # Step 3 — Grammar Correction (optional)
            text_to_translate = processed
            if grammar_fix:
                text_to_translate = grammar.correct(text_to_translate)

            # Step 4 — Neural Machine Translation
            translation, model_used = engine.translate(
                text_to_translate, detected_code, tgt_code
            )

        # ── Display result ───────────────────────────────────────────────
        output_area.markdown(
            f'<div class="translation-output">{translation}</div>',
            unsafe_allow_html=True,
        )

        detected_name = LANG_NAMES.get(detected_code, detected_code.upper())
        flag = LANG_FLAGS.get(detected_code, "🌐")

        st.markdown(
            f"""
            <div class="meta-row">
              <span class="badge">🔍 Detected: {flag} {detected_name}</span>
              <span class="badge">📊 Confidence: {confidence*100:.1f}%</span>
              <span class="badge">🤖 {model_used}</span>
              <span class="badge">📝 {len(translation.split())} words out</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # NLP Analysis expander
        with st.expander("🔬 NLP Preprocessing Details"):
            a1, a2 = st.columns(2)
            with a1:
                st.markdown("**Original Input:**")
                st.code(input_text[:400], language=None)
                tokens = nlp.tokenize(input_text)
                st.markdown(f"**Tokens ({len(tokens)}):** `{tokens[:15]}`")
            with a2:
                st.markdown("**After Grammar Correction:**")
                st.code(text_to_translate[:400], language=None)
                info = nlp.get_language_info(input_text)
                st.markdown(f"""
                - **Char count:** {info['char_count']}
                - **Word count:** {info['word_count']}
                - **Has numbers:** {info['has_numbers']}
                - **Has special chars:** {info['has_special']}
                """)

        st.session_state.last_translation = translation

        # ── TTS ───────────────────────────────────────────────────────────
        st.markdown("### 🔊 Text-to-Speech")
        tts1, tts2 = st.columns(2)
        with tts1:
            if st.button("▶ Play Original"):
                audio = tts.synthesize(input_text, detected_code)
                if audio:
                    st.audio(audio, format="audio/mp3")
                else:
                    st.warning("Install gTTS: `pip install gTTS`")
        with tts2:
            if st.button("▶ Play Translation"):
                audio = tts.synthesize(translation, tgt_code)
                if audio:
                    st.audio(audio, format="audio/mp3")
                else:
                    st.warning("Install gTTS: `pip install gTTS`")

        # ── Download ──────────────────────────────────────────────────────
        download_text(
            f"=== LinguaAI Translation ===\n"
            f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"Original ({detected_name}):\n{input_text}\n\n"
            f"Translation ({tgt_lang_name}):\n{translation}\n\n"
            f"Model: {model_used}\n"
            f"Confidence: {confidence*100:.1f}%\n"
        )

        # ── Save to DB ────────────────────────────────────────────────────
        db.save_translation(
            user_id=st.session_state.user_id,
            src_lang=detected_code,
            tgt_lang=tgt_code,
            src_text=input_text,
            translated_text=translation,
            confidence=confidence,
            model=model_used,
        )

        st.session_state.history.insert(0, {
            "src":        detected_name,
            "tgt":        tgt_lang_name,
            "original":   input_text[:60] + ("…" if len(input_text) > 60 else ""),
            "translated": translation[:60] + ("…" if len(translation) > 60 else ""),
            "time":       datetime.datetime.now().strftime("%H:%M:%S"),
        })


# ════════════════════════════════════════════════════════════════════════════════
#  PAGE 2 — VOICE
# ════════════════════════════════════════════════════════════════════════════════
def page_voice():
    st.markdown('<h1 class="page-title">🎙️ Voice Translation</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="page-sub">Upload audio for transcription, or generate speech from any translated text</p>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        src_name = st.selectbox("Source Language", list(LANGUAGES.keys()), key="v_src")
        src_code = LANGUAGES[src_name]
    with col2:
        tgt_opts = [k for k in LANGUAGES if k != "Auto-Detect"]
        tgt_name = st.selectbox("Target Language", tgt_opts, index=1, key="v_tgt")
        tgt_code = LANGUAGES[tgt_name]

    st.markdown("---")
    st.markdown("### 🎤 Speech-to-Text → Translate")
    st.info(
        "📁 Upload a **.wav / .mp3** audio file. "
        "The system will transcribe it and translate the text."
    )

    uploaded = st.file_uploader("Upload audio", type=["wav", "mp3", "ogg"])
    if uploaded:
        st.audio(uploaded)
        if st.button("🔄 Transcribe & Translate", type="primary"):
            with st.spinner("Transcribing…"):
                transcript = stt.transcribe(uploaded)
            if transcript and not transcript.startswith("["):
                st.success(f"**Transcription:** {transcript}")
                with st.spinner("Translating…"):
                    det, conf = nlp.detect_language(transcript)
                    result, mdl = engine.translate(transcript, det, tgt_code)
                st.markdown(
                    f'<div class="translation-output">{result}</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div class="meta-row">'
                    f'<span class="badge">🔍 {LANG_NAMES.get(det, det.upper())}</span>'
                    f'<span class="badge">📊 {conf*100:.1f}%</span>'
                    f'<span class="badge">🤖 {mdl}</span></div>',
                    unsafe_allow_html=True,
                )
                audio_out = tts.synthesize(result, tgt_code)
                if audio_out:
                    st.markdown("**🔊 Listen to translation:**")
                    st.audio(audio_out, format="audio/mp3")
                download_text(f"Transcript:\n{transcript}\n\nTranslation:\n{result}")
            else:
                st.error(f"Transcription result: {transcript}")

    st.markdown("---")
    st.markdown("### 📢 Text → Speech")
    tts_text = st.text_area("Enter text to speak:", height=100, key="tts_text")
    tts_lang_name = st.selectbox("Language", [k for k in LANGUAGES if k != "Auto-Detect"], key="tts_lang")
    if st.button("🔊 Generate Speech"):
        code = LANGUAGES[tts_lang_name]
        audio = tts.synthesize(tts_text, code)
        if audio:
            st.audio(audio, format="audio/mp3")
            st.success("✅ Speech generated!")
        else:
            st.error("Install gTTS: `pip install gTTS`")


# ════════════════════════════════════════════════════════════════════════════════
#  PAGE 3 — DOCUMENT
# ════════════════════════════════════════════════════════════════════════════════
def page_document():
    st.markdown('<h1 class="page-title">📄 Document Translation</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="page-sub">Translate entire PDFs, text files, or extract and translate text from images via OCR</p>',
        unsafe_allow_html=True,
    )

    tab_doc, tab_ocr = st.tabs(["📑 PDF / Text File", "🖼️ Image OCR"])

    # ── PDF / TXT tab ────────────────────────────────────────────────────────
    with tab_doc:
        d1, d2 = st.columns(2)
        with d1:
            src_d = st.selectbox("From", list(LANGUAGES.keys()), key="doc_src")
        with d2:
            tgt_d = st.selectbox("To", [k for k in LANGUAGES if k != "Auto-Detect"],
                                 index=1, key="doc_tgt")

        doc_file = st.file_uploader("Upload PDF or TXT file", type=["pdf", "txt"])
        if doc_file and st.button("📖 Extract & Translate", type="primary"):
            with st.spinner("Extracting text from document…"):
                raw = pdf_h.extract_text(doc_file)

            if raw and not raw.startswith("["):
                with st.expander("📄 Extracted Text (preview)", expanded=True):
                    st.text(raw[:1500] + ("…" if len(raw) > 1500 else ""))

                src_code = LANGUAGES[src_d]
                tgt_code = LANGUAGES[tgt_d]
                if src_code == "auto":
                    src_code, _ = nlp.detect_language(raw[:500])

                # Chunk-wise translation (handles long documents)
                CHUNK = 400
                chunks = [raw[i:i+CHUNK] for i in range(0, len(raw), CHUNK)]
                limit  = min(50, len(chunks))
                translated_chunks = []
                prog = st.progress(0, text="Translating…")

                for idx, chunk in enumerate(chunks[:limit]):
                    t, _ = engine.translate(chunk, src_code, tgt_code)
                    translated_chunks.append(t)
                    prog.progress((idx + 1) / limit, text=f"Translating chunk {idx+1}/{limit}…")

                full_translation = " ".join(translated_chunks)
                if len(chunks) > limit:
                    full_translation += f"\n\n[...truncated — showing first {limit} chunks of {len(chunks)}]"

                st.text_area("Translated Text", full_translation[:3000], height=250)
                download_text(full_translation, "document_translation.txt")
                st.success(f"✅ Document translated! ({limit} chunks processed)")
            else:
                st.error(f"Extraction failed: {raw}")

    # ── OCR tab ──────────────────────────────────────────────────────────────
    with tab_ocr:
        st.markdown("#### 🖼️ Extract Text from Image → Translate")
        o1, o2 = st.columns(2)
        with o1:
            src_o = st.selectbox("From", list(LANGUAGES.keys()), key="ocr_src")
        with o2:
            tgt_o = st.selectbox("To", [k for k in LANGUAGES if k != "Auto-Detect"],
                                 index=1, key="ocr_tgt")

        img_file = st.file_uploader("Upload Image", type=["png", "jpg", "jpeg"])
        if img_file:
            st.image(img_file, caption="Uploaded Image", use_container_width=True)
            if st.button("🔍 Run OCR & Translate", type="primary"):
                with st.spinner("Running OCR…"):
                    ocr_text = ocr_h.extract_text(img_file)

                if ocr_text and not ocr_text.startswith("["):
                    st.success(f"**OCR Result:** {ocr_text}")
                    sc = LANGUAGES[src_o]
                    tc = LANGUAGES[tgt_o]
                    if sc == "auto":
                        sc, _ = nlp.detect_language(ocr_text)
                    with st.spinner("Translating…"):
                        result, mdl = engine.translate(ocr_text, sc, tc)
                    st.markdown(
                        f'<div class="translation-output">{result}</div>',
                        unsafe_allow_html=True,
                    )
                    download_text(f"OCR Text:\n{ocr_text}\n\nTranslation:\n{result}")
                else:
                    st.error(f"{ocr_text}\n\nInstall: `sudo apt install tesseract-ocr` + `pip install pytesseract Pillow`")


# ════════════════════════════════════════════════════════════════════════════════
#  PAGE 4 — HISTORY
# ════════════════════════════════════════════════════════════════════════════════
def page_history():
    st.markdown('<h1 class="page-title">📋 Translation History</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="page-sub">All past translations saved in SQLite database</p>',
        unsafe_allow_html=True,
    )

    records = db.get_history(limit=200)
    if not records:
        st.info("💡 No translations yet. Head to the Translate page to get started!")
        return

    search = st.text_input("🔍 Search…", placeholder="Filter by word, language, or model")

    import pandas as pd
    df = pd.DataFrame(records, columns=[
        "ID", "User", "Source", "Target",
        "Original Text", "Translated Text",
        "Confidence", "Model", "Timestamp",
    ])
    df["Confidence"] = (df["Confidence"] * 100).round(1).astype(str) + "%"
    df["Original Text"]   = df["Original Text"].str[:70] + "…"
    df["Translated Text"] = df["Translated Text"].str[:70] + "…"

    if search:
        mask = df.apply(
            lambda row: row.astype(str).str.contains(search, case=False).any(), axis=1
        )
        df = df[mask]

    st.caption(f"Showing {len(df)} records")
    st.dataframe(df, use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        if st.button("🗑 Clear All History", type="secondary"):
            db.clear_history()
            st.success("✅ History cleared.")
            st.rerun()
    with c2:
        csv = df.to_csv(index=False)
        b64 = base64.b64encode(csv.encode()).decode()
        st.markdown(
            f'<a href="data:file/csv;base64,{b64}" download="translation_history.csv" '
            f'class="download-btn">⬇ Export as CSV</a>',
            unsafe_allow_html=True,
        )


# ════════════════════════════════════════════════════════════════════════════════
#  PAGE 5 — DASHBOARD
# ════════════════════════════════════════════════════════════════════════════════
def page_dashboard():
    st.markdown('<h1 class="page-title">📊 Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="page-sub">Translation statistics, language distribution, and model usage analytics</p>',
        unsafe_allow_html=True,
    )

    stats = db.get_statistics()

    # KPI row
    k1, k2, k3, k4 = st.columns(4)
    for col, (icon, label, value) in zip(
        [k1, k2, k3, k4],
        [
            ("🌐", "Total Translations", stats["total"]),
            ("🗣️", "Languages Used",     stats["langs"]),
            ("📅", "Today's Count",      stats["today"]),
            ("📊", "Avg Confidence",     f"{stats['avg_conf']:.1f}%"),
        ],
    ):
        col.markdown(
            f"""<div class="kpi-card">
              <div class="kpi-icon">{icon}</div>
              <div class="kpi-value">{value}</div>
              <div class="kpi-label">{label}</div>
            </div>""",
            unsafe_allow_html=True,
        )

    st.markdown("---")

    import pandas as pd

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("📈 Translations Over Time")
        time_data = db.get_translations_over_time()
        if time_data:
            df_time = pd.DataFrame(time_data, columns=["Date", "Count"])
            st.line_chart(df_time.set_index("Date"), color="#58a6ff")
        else:
            st.info("No data yet — start translating!")

    with c2:
        st.subheader("🌍 Target Language Distribution")
        lang_data = db.get_language_distribution()
        if lang_data:
            df_lang = pd.DataFrame(lang_data, columns=["Language", "Count"])
            st.bar_chart(df_lang.set_index("Language"))
        else:
            st.info("No data yet.")

    st.markdown("---")
    st.subheader("🤖 ML Model Usage")
    model_data = db.get_model_usage()
    if model_data:
        df_m = pd.DataFrame(model_data, columns=["Model", "Uses"])
        st.bar_chart(df_m.set_index("Model"))
    else:
        st.info("No model data yet.")

    st.markdown("---")
    st.subheader("📚 NLP Pipeline Summary")
    st.markdown("""
    | Stage | Tool | Description |
    |---|---|---|
    | Text Normalization | `unicodedata`, `re` | Unicode NFKC, lowercase, URL removal |
    | Tokenization | NLTK `word_tokenize` | Word-level tokenization |
    | Stopword Removal | NLTK stopwords | Optional; off for MT to preserve meaning |
    | Language Detection | `langdetect` | Detects language + confidence score |
    | Grammar Correction | `language_tool_python` | Pre-translation grammar fix |
    | Translation | `MarianMT` (HuggingFace) | Helsinki-NLP neural MT models |
    | Fallback | `deep-translator` | Google API when local model unavailable |
    | Text-to-Speech | `gTTS` | Google Text-to-Speech synthesis |
    | Speech-to-Text | `SpeechRecognition` | Google Web Speech API |
    """)


# ════════════════════════════════════════════════════════════════════════════════
#  PAGE 6 — CHATBOT
# ════════════════════════════════════════════════════════════════════════════════
def page_chatbot():
    st.markdown('<h1 class="page-title">🤖 AI Translation Assistant</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="page-sub">Ask about languages, request inline translations, or get grammar tips!</p>',
        unsafe_allow_html=True,
    )

    # Render existing chat
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Welcome message on first load
    if not st.session_state.chat_messages:
        welcome = (
            "👋 Hello! I'm your **LinguaAI Assistant**. I can:\n\n"
            "- Translate phrases inline (try: *translate 'hello' to French*)\n"
            "- Share language facts 🌍\n"
            "- Explain grammar rules\n"
            "- Answer questions about the NLP models\n\n"
            "What would you like to know?"
        )
        st.session_state.chat_messages.append({"role": "assistant", "content": welcome})
        st.rerun()

    # Input
    user_input = st.chat_input("Ask the AI assistant…")
    if user_input:
        st.session_state.chat_messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking…"):
                response = chatbot.respond(user_input, engine, nlp)
            st.markdown(response)
        st.session_state.chat_messages.append({"role": "assistant", "content": response})

    if st.button("🗑 Clear Chat History"):
        st.session_state.chat_messages = []
        st.rerun()


# ════════════════════════════════════════════════════════════════════════════════
#  ROUTER
# ════════════════════════════════════════════════════════════════════════════════
page = st.session_state.current_page
if   page == "Translate":  page_translate()
elif page == "Voice":      page_voice()
elif page == "Document":   page_document()
elif page == "History":    page_history()
elif page == "Dashboard":  page_dashboard()
elif page == "Chatbot":    page_chatbot()
