"""
assets/styles.py
Streamlit custom CSS for LinguaAI.
Dark-mode professional design with a clean typographic hierarchy.
"""


def get_css() -> str:
    return """
<style>
/* ── Google Fonts ────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Root variables ─────────────────────────────────────────────── */
:root {
  --bg-main:    #0d1117;
  --bg-card:    #161b22;
  --bg-sidebar: #0d1117;
  --border:     #30363d;
  --accent:     #58a6ff;
  --accent2:    #3fb950;
  --accent3:    #f78166;
  --text-main:  #e6edf3;
  --text-muted: #8b949e;
  --radius:     12px;
  --font-main:  'Sora', sans-serif;
  --font-mono:  'JetBrains Mono', monospace;
}

/* ── Global reset ───────────────────────────────────────────────── */
html, body, [class*="css"] {
  font-family: var(--font-main) !important;
  background-color: var(--bg-main) !important;
  color: var(--text-main) !important;
}

/* ── Hide Streamlit chrome ──────────────────────────────────────── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; max-width: 1200px; }

/* ── Sidebar ────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
  background: var(--bg-sidebar) !important;
  border-right: 1px solid var(--border);
}
.sidebar-logo {
  font-size: 1.6rem;
  font-weight: 700;
  color: var(--accent);
  letter-spacing: -0.5px;
  padding: 0.5rem 0;
}
.sidebar-tagline {
  font-size: 0.72rem;
  color: var(--text-muted);
  margin-top: -4px;
  margin-bottom: 8px;
}
.sidebar-footer {
  font-size: 0.68rem;
  color: var(--text-muted);
  line-height: 1.5;
}

/* ── Sidebar nav buttons ────────────────────────────────────────── */
section[data-testid="stSidebar"] .stButton > button {
  background: transparent !important;
  border: none !important;
  color: var(--text-muted) !important;
  text-align: left !important;
  font-size: 0.9rem !important;
  padding: 0.5rem 0.75rem !important;
  border-radius: 8px !important;
  transition: background 0.15s, color 0.15s !important;
  width: 100%;
}
section[data-testid="stSidebar"] .stButton > button:hover {
  background: rgba(88,166,255,0.1) !important;
  color: var(--accent) !important;
}

/* ── Main action button ─────────────────────────────────────────── */
.stButton > button[kind="primary"] {
  background: var(--accent) !important;
  color: #0d1117 !important;
  font-weight: 600 !important;
  border: none !important;
  border-radius: 8px !important;
  font-size: 0.9rem !important;
  padding: 0.5rem 1.2rem !important;
  transition: opacity 0.15s !important;
}
.stButton > button[kind="primary"]:hover { opacity: 0.85 !important; }

/* Secondary button */
.stButton > button:not([kind="primary"]) {
  background: var(--bg-card) !important;
  color: var(--text-main) !important;
  border: 1px solid var(--border) !important;
  border-radius: 8px !important;
}
.stButton > button:not([kind="primary"]):hover {
  border-color: var(--accent) !important;
  color: var(--accent) !important;
}

/* ── Page titles ────────────────────────────────────────────────── */
.page-title {
  font-size: 1.9rem;
  font-weight: 700;
  color: var(--text-main);
  margin-bottom: 2px;
}
.page-sub {
  font-size: 0.85rem;
  color: var(--text-muted);
  margin-bottom: 1.2rem;
}

/* ── Cards ──────────────────────────────────────────────────────── */
.card-label {
  font-size: 0.78rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--text-muted);
  margin-bottom: 4px;
}

/* ── Translation output box ─────────────────────────────────────── */
.translation-output {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-left: 3px solid var(--accent2);
  border-radius: var(--radius);
  padding: 1rem 1.2rem;
  min-height: 220px;
  font-size: 1rem;
  line-height: 1.65;
  color: var(--text-main);
  white-space: pre-wrap;
  word-break: break-word;
}

/* ── Meta badges ────────────────────────────────────────────────── */
.meta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 0.75rem;
}
.badge {
  background: rgba(88,166,255,0.08);
  border: 1px solid rgba(88,166,255,0.2);
  color: var(--accent);
  border-radius: 20px;
  padding: 3px 10px;
  font-size: 0.75rem;
  font-family: var(--font-mono);
}

/* ── Arrow center ───────────────────────────────────────────────── */
.arrow-center {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.6rem;
  color: var(--accent);
  padding-top: 1.8rem;
}

/* ── KPI cards ──────────────────────────────────────────────────── */
.kpi-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.25rem;
  text-align: center;
}
.kpi-icon  { font-size: 1.8rem; margin-bottom: 4px; }
.kpi-value { font-size: 2rem; font-weight: 700; color: var(--accent); }
.kpi-label { font-size: 0.78rem; color: var(--text-muted); margin-top: 2px; }

/* ── Download button ────────────────────────────────────────────── */
.download-btn {
  display: inline-block;
  margin-top: 0.5rem;
  padding: 0.45rem 1rem;
  background: rgba(63,185,80,0.1);
  border: 1px solid var(--accent2);
  color: var(--accent2) !important;
  border-radius: 8px;
  font-size: 0.85rem;
  text-decoration: none;
  transition: background 0.15s;
}
.download-btn:hover { background: rgba(63,185,80,0.2); }

/* ── Text inputs & textareas ────────────────────────────────────── */
.stTextArea textarea, .stTextInput input {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  color: var(--text-main) !important;
  border-radius: 8px !important;
  font-family: var(--font-main) !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
  border-color: var(--accent) !important;
  box-shadow: 0 0 0 2px rgba(88,166,255,0.15) !important;
}

/* ── Selectboxes ────────────────────────────────────────────────── */
.stSelectbox > div > div {
  background: var(--bg-card) !important;
  border-color: var(--border) !important;
  color: var(--text-main) !important;
}

/* ── Dataframe ──────────────────────────────────────────────────── */
.stDataFrame { border-radius: var(--radius); overflow: hidden; }

/* ── Tabs ───────────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
  background: var(--bg-card) !important;
  border-radius: 8px;
  padding: 4px;
}
.stTabs [data-baseweb="tab"] {
  color: var(--text-muted) !important;
  border-radius: 6px !important;
}
.stTabs [aria-selected="true"] {
  background: var(--accent) !important;
  color: #0d1117 !important;
}

/* ── Expander ───────────────────────────────────────────────────── */
.streamlit-expanderHeader {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: 8px !important;
  color: var(--text-main) !important;
}

/* ── Scrollbar ──────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg-main); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

/* ── Chat messages ──────────────────────────────────────────────── */
.stChatMessage { background: var(--bg-card) !important; border-radius: var(--radius) !important; }

/* ── Info / Warning / Success ───────────────────────────────────── */
.stAlert { border-radius: var(--radius) !important; }

/* ── Dividers ───────────────────────────────────────────────────── */
hr { border-color: var(--border) !important; }
</style>
"""
