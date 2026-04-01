"""
MedRAG KZ — Streamlit UI
AI-assistant for Kazakhstani pharmaceutical and medical regulatory documents.
"""

import streamlit as st
from streamlit import session_state as ss

# ──────────────────────────────────────────────
# Page config — MUST be first Streamlit call
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="MedRAG KZ | Медицинский регулятор",
    page_icon="⚕️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# Custom CSS — dark government-style theme
# ──────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');

/* ── Root variables ── */
:root {
    --bg-primary:   #0a0e1a;
    --bg-secondary: #0f1525;
    --bg-card:      #131929;
    --bg-input:     #1a2035;
    --border:       #1e2d4a;
    --border-light: #253558;
    --cyan:         #00d4ff;
    --cyan-dim:     #00a8cc;
    --cyan-glow:    rgba(0,212,255,0.15);
    --green:        #00e676;
    --amber:        #ffa726;
    --red:          #ef5350;
    --text-primary: #e8eaf6;
    --text-secondary:#8892b0;
    --text-muted:   #4a5568;
    --user-bubble:  #1a2f5a;
    --bot-bubble:   #0f1e35;
    --shadow:       0 4px 24px rgba(0,0,0,0.6);
}

/* ── Global reset ── */
html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif !important;
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2rem !important; max-width: 100% !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] .stButton>button {
    background: linear-gradient(135deg, #004d7a, #006d9e) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    letter-spacing: 0.5px !important;
    transition: all 0.25s ease !important;
    width: 100% !important;
}
[data-testid="stSidebar"] .stButton>button:hover {
    background: linear-gradient(135deg, #006d9e, #00a8cc) !important;
    box-shadow: 0 0 18px var(--cyan-glow) !important;
    transform: translateY(-1px) !important;
}

/* ── Text inputs ── */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: var(--bg-input) !important;
    border: 1px solid var(--border-light) !important;
    color: var(--text-primary) !important;
    border-radius: 6px !important;
    font-family: 'IBM Plex Mono', monospace !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: var(--cyan) !important;
    box-shadow: 0 0 0 2px var(--cyan-glow) !important;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    background: var(--bg-input) !important;
    border: 1px dashed var(--border-light) !important;
    border-radius: 8px !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Logo / header area ── */
.medrag-header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0.5rem 0 1.5rem 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 1.5rem;
}
.medrag-logo-icon {
    font-size: 2.4rem;
    filter: drop-shadow(0 0 8px var(--cyan));
}
.medrag-logo-text h1 {
    margin: 0;
    font-size: 1.65rem;
    font-weight: 700;
    background: linear-gradient(90deg, var(--cyan), #a8d8ea);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: 1px;
}
.medrag-logo-text p {
    margin: 0;
    font-size: 0.72rem;
    color: var(--text-muted);
    letter-spacing: 2px;
    text-transform: uppercase;
}

/* ── Status badge ── */
.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.5px;
}
.status-ready {
    background: rgba(0,230,118,0.1);
    border: 1px solid rgba(0,230,118,0.35);
    color: var(--green);
}
.status-empty {
    background: rgba(255,167,38,0.1);
    border: 1px solid rgba(255,167,38,0.35);
    color: var(--amber);
}
.status-dot {
    width: 7px; height: 7px;
    border-radius: 50%;
    animation: pulse 2s infinite;
}
.dot-green  { background: var(--green); }
.dot-amber  { background: var(--amber); }
@keyframes pulse {
    0%,100% { opacity: 1; transform: scale(1); }
    50%      { opacity: 0.5; transform: scale(1.4); }
}

/* ── Stat cards ── */
.stats-row { display: flex; gap: 14px; margin: 1.2rem 0; }
.stat-card {
    flex: 1;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 18px 20px;
    position: relative;
    overflow: hidden;
    transition: border-color 0.25s ease, box-shadow 0.25s ease;
}
.stat-card:hover {
    border-color: var(--cyan-dim);
    box-shadow: 0 0 20px var(--cyan-glow);
}
.stat-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, var(--cyan), transparent);
}
.stat-card-icon { font-size: 1.4rem; margin-bottom: 6px; }
.stat-card-value {
    font-size: 2rem;
    font-weight: 700;
    font-family: 'IBM Plex Mono', monospace;
    color: var(--cyan);
    line-height: 1;
}
.stat-card-label {
    font-size: 0.72rem;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 4px;
}

/* ── Chat container ── */
.chat-container {
    display: flex;
    flex-direction: column;
    gap: 16px;
    padding: 8px 0 100px 0;
    min-height: 300px;
}

/* ── Chat bubbles ── */
.chat-bubble {
    display: flex;
    gap: 12px;
    max-width: 88%;
    animation: fadeSlideIn 0.3s ease;
}
@keyframes fadeSlideIn {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}
.bubble-user  { margin-left: auto; flex-direction: row-reverse; }
.bubble-avatar {
    width: 36px; height: 36px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
}
.avatar-user { background: linear-gradient(135deg, #004d7a, #006d9e); }
.avatar-bot  { background: linear-gradient(135deg, #1a2f5a, #0f3460); border: 1px solid var(--border-light); }
.bubble-content {
    background: var(--bot-bubble);
    border: 1px solid var(--border);
    border-radius: 12px 12px 12px 2px;
    padding: 12px 16px;
    line-height: 1.65;
    font-size: 0.9rem;
}
.bubble-user .bubble-content {
    background: var(--user-bubble);
    border-color: var(--border-light);
    border-radius: 12px 12px 2px 12px;
    color: var(--text-primary);
}

/* ── Sources block ── */
.sources-block {
    margin-top: 10px;
    padding: 10px 14px;
    background: rgba(0,212,255,0.04);
    border: 1px solid rgba(0,212,255,0.15);
    border-radius: 8px;
    font-size: 0.78rem;
}
.sources-title {
    color: var(--cyan);
    font-weight: 600;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 6px;
}
.source-item {
    color: var(--text-secondary);
    padding: 2px 0;
    display: flex;
    align-items: flex-start;
    gap: 6px;
}
.source-item::before { content: '▸'; color: var(--cyan-dim); flex-shrink: 0; }

/* ── Example query buttons ── */
.example-grid { display: flex; flex-direction: column; gap: 8px; margin-top: 1rem; }
.example-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 10px 14px;
    cursor: pointer;
    font-size: 0.83rem;
    color: var(--text-secondary);
    transition: all 0.2s ease;
    text-align: left;
}
.example-card:hover {
    border-color: var(--cyan-dim);
    color: var(--text-primary);
    background: rgba(0,212,255,0.05);
}

/* ── Chat input area ── */
.stForm { background: transparent !important; }
[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(135deg, #004d7a 0%, #00a8cc 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.5rem !important;
    transition: all 0.25s ease !important;
    width: 100%;
}
[data-testid="stFormSubmitButton"] > button:hover {
    box-shadow: 0 0 20px var(--cyan-glow) !important;
    transform: translateY(-1px) !important;
}

/* ── Alerts ── */
.stAlert { border-radius: 8px !important; }

/* ── File list in sidebar ── */
.file-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 10px;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 6px;
    margin-bottom: 6px;
    font-size: 0.8rem;
    color: var(--text-secondary);
    word-break: break-all;
}
.file-item-icon { color: var(--cyan); flex-shrink: 0; }

/* ── Welcome panel ── */
.welcome-panel {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 28px 32px;
    text-align: center;
    margin: 2rem 0;
}
.welcome-panel h2 {
    color: var(--cyan);
    font-size: 1.2rem;
    margin-bottom: 8px;
}
.welcome-panel p {
    color: var(--text-secondary);
    font-size: 0.88rem;
    line-height: 1.6;
}

/* ── Section label ── */
.section-label {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 8px;
}

/* ── Sidebar file count pill ── */
.pill {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 10px;
    font-size: 0.72rem;
    font-family: 'IBM Plex Mono', monospace;
    background: rgba(0,212,255,0.12);
    color: var(--cyan);
    border: 1px solid rgba(0,212,255,0.25);
}
</style>
""",
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────
# Session state initialisation
# ──────────────────────────────────────────────
defaults = {
    "messages": [],          # {"role": "user"|"assistant", "content": str, "sources": list}
    "rag_chain": None,
    "memory": None,
    "api_key": "",
    "example_query": "",
}
for k, v in defaults.items():
    if k not in ss:
        ss[k] = v

# ──────────────────────────────────────────────
# Lazy import of rag_pipeline (avoids import
# errors when deps are missing — shows a clear
# message instead of a traceback)
# ──────────────────────────────────────────────
try:
    import rag_pipeline as rp
    RAG_AVAILABLE = True
except ImportError as _e:
    RAG_AVAILABLE = False
    RAG_IMPORT_ERROR = str(_e)

# ──────────────────────────────────────────────
# Helper functions
# ──────────────────────────────────────────────

def reset_chain():
    """Invalidate cached chain so it's rebuilt on next query."""
    ss.rag_chain = None
    ss.memory = None


def get_chain():
    """Return a cached RAG chain, rebuilding if necessary."""
    if not RAG_AVAILABLE:
        st.error(f"RAG dependencies missing: {RAG_IMPORT_ERROR}")
        return None, None
    if not ss.api_key:
        st.warning("⚠️ Введите API-ключ OpenAI в боковой панели.")
        return None, None
    if ss.rag_chain is None:
        with st.spinner("Инициализация RAG-цепочки…"):
            chain, mem = rp.build_rag_chain(ss.api_key, ss.memory)
            ss.rag_chain = chain
            ss.memory = mem
    return ss.rag_chain, ss.memory


def format_sources(source_docs) -> list[str]:
    seen = set()
    items = []
    for doc in source_docs:
        m = doc.metadata
        key = (m.get("filename", "?"), m.get("page", "?"))
        if key not in seen:
            seen.add(key)
            items.append(f"{m.get('filename', 'Неизвестен')} — стр. {m.get('page', '?')}")
    return items


def render_stat_card(icon: str, value, label: str):
    st.markdown(
        f"""<div class="stat-card">
                <div class="stat-card-icon">{icon}</div>
                <div class="stat-card-value">{value}</div>
                <div class="stat-card-label">{label}</div>
            </div>""",
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """<div style="padding:0 0 1rem 0">
            <div style="font-size:1.5rem">⚕️</div>
            <div style="font-size:1rem;font-weight:700;color:#00d4ff;letter-spacing:1px">MedRAG KZ</div>
            <div style="font-size:0.65rem;color:#4a5568;letter-spacing:2px;text-transform:uppercase">Мед. регулятор ИИ</div>
        </div>""",
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # ── API Key ──
    st.markdown('<div class="section-label">🔑 OpenAI API-ключ</div>', unsafe_allow_html=True)
    api_key_input = st.text_input(
        "API Key",
        value=ss.api_key,
        type="password",
        placeholder="sk-...",
        label_visibility="collapsed",
        key="api_key_input",
    )
    if api_key_input != ss.api_key:
        ss.api_key = api_key_input
        reset_chain()  # rebuild chain with new key

    st.markdown("---")

    # ── PDF Upload ──
    st.markdown('<div class="section-label">📄 Загрузка документов</div>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "Загрузите PDF-файлы",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
        key="pdf_uploader",
    )

    if uploaded_files:
        st.markdown(
            f'<div style="margin:8px 0 6px 0;font-size:0.78rem;color:#8892b0;">'
            f'Выбрано файлов: <span class="pill">{len(uploaded_files)}</span></div>',
            unsafe_allow_html=True,
        )

    index_btn = st.button(
        "⚙️ Индексировать документы",
        disabled=not uploaded_files or not ss.api_key,
        use_container_width=True,
    )

    if index_btn and uploaded_files and ss.api_key:
        if not RAG_AVAILABLE:
            st.error(f"Зависимости RAG не установлены: {RAG_IMPORT_ERROR}")
        else:
            progress_bar = st.progress(0, text="Начало индексации…")

            def _progress(idx, total, name):
                pct = int((idx / total) * 100)
                short = name if len(name) < 30 else name[:27] + "…"
                progress_bar.progress(pct, text=f"[{idx+1}/{total}] {short}")

            files_data = [(f.name, f.read()) for f in uploaded_files]
            with st.spinner("Идёт индексация…"):
                result = rp.ingest_pdfs(files_data, ss.api_key, progress_callback=_progress)

            progress_bar.empty()
            reset_chain()

            n_ing = len(result["ingested"])
            n_skip = len(result["skipped"])
            n_chunks = result["new_chunks"]

            if n_ing:
                st.success(f"✅ Добавлено: {n_ing} файл(ов), {n_chunks} фрагментов")
            if n_skip:
                st.info(f"⏭ Пропущено (уже есть): {n_skip} файл(ов)")

    st.markdown("---")

    # ── Indexed file list ──
    st.markdown('<div class="section-label">📚 Проиндексированные файлы</div>', unsafe_allow_html=True)
    if RAG_AVAILABLE and ss.api_key:
        try:
            stats = rp.get_collection_stats(ss.api_key)
            fnames = stats.get("filenames", [])
            if fnames:
                for fn in fnames:
                    short = fn if len(fn) < 36 else fn[:33] + "…"
                    st.markdown(
                        f'<div class="file-item"><span class="file-item-icon">📑</span>{short}</div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown(
                    '<div style="color:#4a5568;font-size:0.8rem;padding:8px 0">Нет проиндексированных файлов</div>',
                    unsafe_allow_html=True,
                )
        except Exception:
            st.markdown(
                '<div style="color:#4a5568;font-size:0.8rem">Не удалось загрузить список</div>',
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            '<div style="color:#4a5568;font-size:0.8rem;padding:8px 0">Введите API-ключ для просмотра</div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ── Clear chat ──
    if st.button("🗑️ Очистить историю чата", use_container_width=True):
        ss.messages = []
        ss.memory = None
        ss.rag_chain = None
        st.rerun()

# ──────────────────────────────────────────────
# Main area — header
# ──────────────────────────────────────────────
st.markdown(
    """<div class="medrag-header">
        <div class="medrag-logo-icon">⚕️</div>
        <div class="medrag-logo-text">
            <h1>MedRAG KZ</h1>
            <p>Казахстанский фармацевтический регулятор · AI-ассистент</p>
        </div>
    </div>""",
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────
# Stat cards + status badge
# ──────────────────────────────────────────────
stats = {"total_docs": 0, "total_pages": 0, "total_chunks": 0}
if RAG_AVAILABLE and ss.api_key:
    try:
        stats = rp.get_collection_stats(ss.api_key)
    except Exception:
        pass

is_ready = stats["total_chunks"] > 0

col_badge, col_spacer = st.columns([1, 3])
with col_badge:
    if is_ready:
        st.markdown(
            '<div class="status-badge status-ready">'
            '<span class="status-dot dot-green"></span>База знаний активна</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="status-badge status-empty">'
            '<span class="status-dot dot-amber"></span>База знаний пуста</div>',
            unsafe_allow_html=True,
        )

st.markdown('<div class="stats-row">', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
with c1:
    render_stat_card("📄", stats["total_docs"], "Документов")
with c2:
    render_stat_card("📃", stats["total_pages"], "Страниц")
with c3:
    render_stat_card("🧩", stats["total_chunks"], "Фрагментов")
st.markdown("</div>", unsafe_allow_html=True)

st.markdown("---")

# ──────────────────────────────────────────────
# Chat history rendering
# ──────────────────────────────────────────────
chat_area = st.container()

EXAMPLE_QUERIES = [
    "Каковы требования к регистрации лекарственных средств в Казахстане?",
    "Какие документы нужны для получения лицензии на фармацевтическую деятельность?",
    "Что такое GMP и каковы требования к производителям?",
    "Как проходит контроль качества медицинских изделий?",
]

with chat_area:
    if not ss.messages:
        # Welcome panel + example queries
        st.markdown(
            """<div class="welcome-panel">
                <h2>Добро пожаловать в MedRAG KZ</h2>
                <p>Загрузите регуляторные PDF-документы в боковой панели, а затем задайте вопрос.<br>
                Ассистент ответит на русском, казахском или английском языке и укажет источники.</p>
            </div>""",
            unsafe_allow_html=True,
        )
        if is_ready:
            st.markdown(
                '<div class="section-label" style="margin-top:1rem">💡 Примеры запросов</div>',
                unsafe_allow_html=True,
            )
            for q in EXAMPLE_QUERIES:
                if st.button(q, key=f"ex_{q[:20]}", use_container_width=True):
                    ss.example_query = q
                    st.rerun()
    else:
        for msg in ss.messages:
            role = msg["role"]
            content = msg["content"]
            sources = msg.get("sources", [])

            if role == "user":
                st.markdown(
                    f"""<div class="chat-bubble bubble-user">
                        <div class="bubble-avatar avatar-user">👤</div>
                        <div class="bubble-content">{content}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
            else:
                sources_html = ""
                if sources:
                    items_html = "".join(
                        f'<div class="source-item">{s}</div>' for s in sources
                    )
                    sources_html = (
                        f'<div class="sources-block">'
                        f'<div class="sources-title">📎 Источники</div>'
                        f"{items_html}"
                        f"</div>"
                    )
                st.markdown(
                    f"""<div class="chat-bubble">
                        <div class="bubble-avatar avatar-bot">🤖</div>
                        <div class="bubble-content">{content}{sources_html}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

# ──────────────────────────────────────────────
# Chat input form (prevents re-runs on each key)
# ──────────────────────────────────────────────
with st.form("chat_form", clear_on_submit=True):
    default_val = ss.example_query if ss.example_query else ""
    user_input = st.text_area(
        "Ваш вопрос",
        value=default_val,
        placeholder="Введите вопрос на русском, казахском или английском…",
        height=80,
        label_visibility="collapsed",
        key="user_question",
    )
    submitted = st.form_submit_button("🔍 Отправить", use_container_width=True)

# Clear example query after it's been placed in the form
if ss.example_query:
    ss.example_query = ""

if submitted and user_input.strip():
    question = user_input.strip()

    # Add user message
    ss.messages.append({"role": "user", "content": question, "sources": []})

    if not ss.api_key:
        ss.messages.append({
            "role": "assistant",
            "content": "⚠️ Пожалуйста, введите API-ключ OpenAI в боковой панели.",
            "sources": [],
        })
    elif not is_ready:
        ss.messages.append({
            "role": "assistant",
            "content": "⚠️ База знаний пуста. Загрузите PDF-документы и нажмите «Индексировать».",
            "sources": [],
        })
    else:
        chain, _ = get_chain()
        if chain:
            with st.spinner("Анализирую документы…"):
                try:
                    resp = chain({"question": question})
                    answer = resp.get("answer", "Ответ не найден.")
                    source_docs = resp.get("source_documents", [])
                    sources = format_sources(source_docs)
                    ss.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                    })
                except Exception as exc:
                    ss.messages.append({
                        "role": "assistant",
                        "content": f"❌ Ошибка: {exc}",
                        "sources": [],
                    })

    st.rerun()
