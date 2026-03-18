import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from injestion.youtube_loader import Transcript
from rag.vectorstore import vectorstore
from rag.retreval import retreive
from rag.generator import prpt

st.set_page_config(
    page_title="YouTube Chat",
    page_icon="▶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'DM Mono', monospace;
    background-color: #0A0A0F;
    color: #E8E6E1;
}

.stApp {
    background: #0A0A0F;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; padding-bottom: 2rem; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #0F0F18 !important;
    border-right: 1px solid #1E1E2E;
}

[data-testid="stSidebar"] > div {
    padding: 2rem 1.5rem;
}

/* ── Title Block ── */
.title-block {
    padding: 2.5rem 0 1.5rem 0;
    border-bottom: 1px solid #1E1E2E;
    margin-bottom: 2rem;
}

.title-block h1 {
    font-family: 'Syne', sans-serif;
    font-size: 2.8rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: #FFFFFF;
    margin: 0;
    line-height: 1;
}

.title-block h1 span {
    color: #FF3B3B;
}

.title-block p {
    font-size: 0.78rem;
    color: #555566;
    margin-top: 0.5rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}

/* ── Sidebar header ── */
.sidebar-label {
    font-family: 'Syne', sans-serif;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #FF3B3B;
    margin-bottom: 1rem;
}

/* ── Input ── */
[data-testid="stTextInput"] input {
    background: #13131F !important;
    border: 1px solid #1E1E2E !important;
    border-radius: 6px !important;
    color: #E8E6E1 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.82rem !important;
    padding: 0.6rem 0.9rem !important;
    transition: border-color 0.2s;
}

[data-testid="stTextInput"] input:focus {
    border-color: #FF3B3B !important;
    box-shadow: 0 0 0 2px rgba(255, 59, 59, 0.1) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: #FF3B3B !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 6px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    padding: 0.6rem 1.2rem !important;
    transition: all 0.2s ease !important;
    width: 100%;
}

.stButton > button:hover {
    background: #CC2222 !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 20px rgba(255, 59, 59, 0.3) !important;
}

.stButton > button:active {
    transform: translateY(0px);
}

/* ── Clear button variant ── */
button[kind="secondary"] {
    background: transparent !important;
    border: 1px solid #1E1E2E !important;
    color: #555566 !important;
}

button[kind="secondary"]:hover {
    border-color: #FF3B3B !important;
    color: #FF3B3B !important;
    background: transparent !important;
    box-shadow: none !important;
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    padding: 0.8rem 0 !important;
}

/* User message bubble */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: #13131F !important;
    border-radius: 10px !important;
    border: 1px solid #1E1E2E !important;
    padding: 1rem 1.2rem !important;
    margin-bottom: 0.5rem;
}

/* Assistant message bubble */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    background: #0F0F18 !important;
    border-radius: 10px !important;
    border: 1px solid #1E1E2E !important;
    border-left: 3px solid #FF3B3B !important;
    padding: 1rem 1.2rem !important;
    margin-bottom: 0.5rem;
}

/* ── Chat input ── */
[data-testid="stChatInput"] {
    background: #13131F !important;
    border: 1px solid #1E1E2E !important;
    border-radius: 8px !important;
}

[data-testid="stChatInput"] textarea {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.85rem !important;
    color: #E8E6E1 !important;
    background: transparent !important;
}

[data-testid="stChatInput"]:focus-within {
    border-color: #FF3B3B !important;
    box-shadow: 0 0 0 2px rgba(255,59,59,0.1) !important;
}

/* ── Expander (citations) ── */
[data-testid="stExpander"] {
    background: #0D0D16 !important;
    border: 1px solid #1E1E2E !important;
    border-radius: 6px !important;
    margin-top: 0.5rem;
}

[data-testid="stExpander"] summary {
    font-size: 0.72rem !important;
    color: #555566 !important;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

[data-testid="stExpander"] summary:hover {
    color: #FF3B3B !important;
}

/* ── Divider ── */
hr {
    border-color: #1E1E2E !important;
    margin: 1.5rem 0 !important;
}

/* ── Info / success / error boxes ── */
[data-testid="stAlert"] {
    background: #13131F !important;
    border-radius: 6px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.82rem !important;
}

/* ── Spinner ── */
[data-testid="stSpinner"] {
    color: #FF3B3B !important;
}

/* ── Video embed ── */
iframe {
    border-radius: 8px !important;
    border: 1px solid #1E1E2E !important;
}

/* ── Citation card ── */
.cite-card {
    background: #13131F;
    border: 1px solid #1E1E2E;
    border-left: 2px solid #FF3B3B;
    border-radius: 4px;
    padding: 0.6rem 0.8rem;
    margin-bottom: 0.5rem;
    font-size: 0.75rem;
    color: #888899;
    line-height: 1.5;
}

.cite-card a {
    color: #FF3B3B !important;
    text-decoration: none;
    font-weight: 600;
}

.cite-card a:hover {
    text-decoration: underline;
}

/* ── Empty state ── */
.empty-state {
    text-align: center;
    padding: 5rem 2rem;
    color: #2A2A3A;
}

.empty-state .icon {
    font-size: 4rem;
    margin-bottom: 1rem;
    display: block;
}

.empty-state h3 {
    font-family: 'Syne', sans-serif;
    font-size: 1.2rem;
    font-weight: 700;
    color: #2A2A3A;
    margin-bottom: 0.5rem;
}

.empty-state p {
    font-size: 0.78rem;
    color: #1E1E2E;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #0A0A0F; }
::-webkit-scrollbar-thumb { background: #1E1E2E; border-radius: 2px; }
::-webkit-scrollbar-thumb:hover { background: #FF3B3B; }
</style>
""", unsafe_allow_html=True)


# ── Session State ──────────────────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "retriever" not in st.session_state:
    st.session_state.retriever = None
if "video_loaded" not in st.session_state:
    st.session_state.video_loaded = False
if "video_id" not in st.session_state:
    st.session_state.video_id = None


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-label">▶ Load Video</div>', unsafe_allow_html=True)

    url = st.text_input("", placeholder="https://youtube.com/watch?v=...", label_visibility="collapsed")

    if st.button("LOAD VIDEO", use_container_width=True):
        if url:
            with st.spinner("Building index..."):
                try:
                    full_text, segments, video_id = Transcript(url)
                    vs = vectorstore(full_text, segments, video_id)
                    st.session_state.retriever = retreive(vs)
                    st.session_state.video_loaded = True
                    st.session_state.chat_history = []
                    st.session_state.video_id = video_id
                    st.success("Ready to chat.")
                except Exception as e:
                    st.error(f"{e}")
        else:
            st.warning("Enter a YouTube URL first.")

    if st.session_state.video_loaded:
        st.divider()
        st.markdown('<div class="sidebar-label">Preview</div>', unsafe_allow_html=True)
        st.video(f"https://www.youtube.com/watch?v={st.session_state.video_id}")
        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            if st.button("CLEAR", use_container_width=True):
                st.session_state.chat_history = []
                st.rerun()
        with col2:
            msg_count = len(st.session_state.chat_history)
            st.markdown(
                f'<div style="text-align:center;padding:0.6rem;font-size:0.7rem;color:#555566;">'
                f'{msg_count} msg{"s" if msg_count != 1 else ""}</div>',
                unsafe_allow_html=True
            )


# ── Main Area ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="title-block">
    <h1>YOUTUBE<span>CHAT</span></h1>
    <p>Retrieval-augmented video intelligence</p>
</div>
""", unsafe_allow_html=True)

if not st.session_state.video_loaded:
    st.markdown("""
    <div class="empty-state">
        <span class="icon">▶</span>
        <h3>No video loaded</h3>
        <p>Paste a YouTube URL in the sidebar</p>
    </div>
    """, unsafe_allow_html=True)
else:
    # Chat history
    for msg in st.session_state.chat_history:
        with st.chat_message("user"):
            st.write(msg["user"])
        with st.chat_message("assistant"):
            st.write(msg["assistant"])
            if "citations" in msg and msg["citations"]:
                with st.expander(f"📎  {len(msg['citations'])} sources"):
                    for i, cite in enumerate(msg["citations"], 1):
                        st.markdown(
                            f'<div class="cite-card">'
                            f'<a href="{cite["url"]}" target="_blank">⏱ {cite["timestamp"]}</a>'
                            f' &nbsp;·&nbsp; {cite["text"][:180]}...'
                            f'</div>',
                            unsafe_allow_html=True
                        )

    # Input
    question = st.chat_input("Ask anything about the video...")

    if question:
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner(""):
                docs = st.session_state.retriever.invoke(question)
                context = "\n\n".join([d.page_content for d in docs])
                answer = prpt(context, question, st.session_state.chat_history)

            st.write(answer)

            citations = [
                {
                    "timestamp": d.metadata.get("timestamp", "N/A"),
                    "url": d.metadata.get("url", "#"),
                    "text": d.page_content
                }
                for d in docs
            ]

            if citations:
                with st.expander(f"📎  {len(citations)} sources"):
                    for i, cite in enumerate(citations, 1):
                        st.markdown(
                            f'<div class="cite-card">'
                            f'<a href="{cite["url"]}" target="_blank">⏱ {cite["timestamp"]}</a>'
                            f' &nbsp;·&nbsp; {cite["text"][:180]}...'
                            f'</div>',
                            unsafe_allow_html=True
                        )

        st.session_state.chat_history.append({
            "user": question,
            "assistant": answer,
            "citations": citations
        })