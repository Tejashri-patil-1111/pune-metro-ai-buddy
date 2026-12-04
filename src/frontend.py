"""
Milestone 8 (Polished): Pune Metro AI Buddy - Puneri Pagadi & Multi-Theme Portal
Features:
- Custom Pune Metro + Puneri Pagadi SVG Emblem Logo in Hero Banner
- 4 High-Contrast Themes (Midnight Metro, Pune Daylight, Pink Line Neon, Aqua Express)
- High-visibility styled Chat Input box across all themes
- Animated Dual Metro Trains gliding on glowing tracks behind the UI
- Real-Time Cost Calculator in Indian Rupees (₹ INR)
- Clean commuter-focused UI (no internal cloud vendor branding)
"""
import base64
from pathlib import Path
import os
import base64
from pathlib import Path
import requests
import streamlit as st
from datetime import datetime

ROOT_DIR = Path(__file__).resolve().parent.parent

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


def load_logo_b64(filename: str) -> str:
    """Search assets/, root, and data/ for a logo image and return base64 data URI."""
    candidates = [
        ROOT_DIR / "assets" / filename,
        ROOT_DIR / filename,
        ROOT_DIR / "data" / filename,
    ]
    for path in candidates:
        if path.exists():
            encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
            return f"data:image/png;base64,{encoded}"
    return ""


METRO_LOGO_URI = load_logo_b64("Metro_logo.png")
PAGADI_LOGO_URI = load_logo_b64("Puneri_pagadi_logo.png")


def load_logo_base64(filename: str) -> str:
    """Search common project folders for an image and return a base64 data URI."""
    candidates = [
        ROOT_DIR / filename,
        ROOT_DIR / "assets" / filename,
        ROOT_DIR / "images" / filename,
        ROOT_DIR / "data" / filename,
    ]
    for path in candidates:
        if path.exists():
            encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
            return f"data:image/png;base64,{encoded}"
    return ""


METRO_LOGO_URI = load_logo_b64("Metro_logo.png")
PAGADI_LOGO_URI = load_logo_b64("Puneri_pagadi_logo.png")


METRO_LOGO_URI = load_logo_base64("Metro_logo.png")
PAGADI_LOGO_URI = load_logo_base64("Puneri_pagadi_logo.png")

# Blended AI token pricing estimate in INR (~₹0.0507 per 1,000 tokens)
INR_PER_TOKEN = 0.0000507

st.set_page_config(
    page_title="Pune Metro AI Buddy",
    page_icon="🚇",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# Theme Definitions (High-Contrast & Distinct)
# ---------------------------------------------------------
THEMES = {
    "🌃 Midnight Metro (Dark)": {
        "bg": "#090e1a",
        "text": "#f8fafc",
        "subtext": "#cbd5e1",
        "card_bg": "rgba(15, 23, 42, 0.80)",
        "sidebar_bg": "rgba(12, 18, 34, 0.94)",
        "border": "rgba(168, 85, 247, 0.35)",
        "accent": "#c084fc",
        "btn_bg": "rgba(147, 51, 234, 0.22)",
        "chat_input_bg": "#1e293b",
        "chat_input_text": "#f8fafc",
        "chat_input_placeholder": "#94a3b8",
        "chat_input_border": "#a855f7",
        "hero_grad": "linear-gradient(135deg, rgba(147,51,234,0.34), rgba(6,182,212,0.22), rgba(236,72,153,0.30))",
        "train_opacity": "0.34",
        "is_light": False,
    },
    "☀️ Pune Daylight (Light)": {
        "bg": "#e8eef5",
        "text": "#0f172a",
        "subtext": "#334155",
        "card_bg": "rgba(255, 255, 255, 0.92)",
        "sidebar_bg": "linear-gradient(180deg, #dbeafe 0%, #ede9fe 100%)",
        "border": "rgba(79, 70, 229, 0.28)",
        "accent": "#4f46e5",
        "btn_bg": "rgba(255, 255, 255, 0.85)",
        "chat_input_bg": "#ffffff",
        "chat_input_text": "#0f172a",
        "chat_input_placeholder": "#475569",
        "chat_input_border": "#4f46e5",
        "hero_grad": "linear-gradient(135deg, rgba(147,51,234,0.16), rgba(6,182,212,0.18), rgba(236,72,153,0.16))",
        "train_opacity": "0.26",
        "is_light": True,
    },
    "🩷 Pink Line Neon": {
        "bg": "#1a061f",
        "text": "#fdf2f8",
        "subtext": "#fbcfe8",
        "card_bg": "rgba(56, 12, 64, 0.80)",
        "sidebar_bg": "rgba(30, 8, 36, 0.94)",
        "border": "rgba(236, 72, 153, 0.45)",
        "accent": "#f472b6",
        "btn_bg": "rgba(236, 72, 153, 0.24)",
        "chat_input_bg": "#3b1045",
        "chat_input_text": "#fdf2f8",
        "chat_input_placeholder": "#f9a8d4",
        "chat_input_border": "#ec4899",
        "hero_grad": "linear-gradient(135deg, rgba(236,72,153,0.44), rgba(168,85,247,0.32))",
        "train_opacity": "0.42",
        "is_light": False,
    },
    "🩵 Aqua Express": {
        "bg": "#041c26",
        "text": "#ecfeff",
        "subtext": "#a5f3fc",
        "card_bg": "rgba(8, 51, 68, 0.80)",
        "sidebar_bg": "rgba(5, 32, 44, 0.94)",
        "border": "rgba(6, 182, 212, 0.42)",
        "accent": "#22d3ee",
        "btn_bg": "rgba(6, 182, 212, 0.22)",
        "chat_input_bg": "#0c3b4d",
        "chat_input_text": "#ecfeff",
        "chat_input_placeholder": "#67e8f9",
        "chat_input_border": "#06b6d4",
        "hero_grad": "linear-gradient(135deg, rgba(6,182,212,0.40), rgba(59,130,246,0.28))",
        "train_opacity": "0.38",
        "is_light": False,
    },
}

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_tokens" not in st.session_state:
    st.session_state.session_tokens = 0
if "session_queries" not in st.session_state:
    st.session_state.session_queries = 0

# ---------------------------------------------------------
# Sidebar: Theme Switcher, System Status, Quick Prompts, Cost at Bottom-Left
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("## 🎨 Portal Theme")
    selected_theme_name = st.selectbox(
        "Choose UI Theme",
        list(THEMES.keys()),
        index=0,
        label_visibility="collapsed",
    )
    theme = THEMES[selected_theme_name]

    st.divider()
    st.markdown("## 🚦 System Status")
    try:
        health = requests.get(f"{API_BASE_URL}/health", timeout=3).json()
        st.success(f"🟢 {health.get('status', 'healthy').upper()} | Pune Metro AI")
    except Exception:
        st.error("🔴 Service Offline — start backend first")

    st.divider()
    st.markdown("## ⚡ Quick Commuter Prompts")
    sample_questions = [
        "🚇 How do I go from Vanaz to Hinjawadi Phase 3?",
        "🩷 List all key stations on the Pink Line.",
        "📱 How can I book a ticket on WhatsApp?",
        "🚲 Can I carry my bicycle inside Pune Metro?",
        "🎓 What are student and weekend discounts?",
        "🅿️ Which stations have parking & feeder buses?",
    ]
    for q in sample_questions:
        clean_q = q.split(" ", 1)[1]
        if st.button(q, use_container_width=True):
            st.session_state["pending_prompt"] = clean_q

    st.divider()
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.session_tokens = 0
            st.session_state.session_queries = 0
            st.rerun()
    with col_b2:
        if st.session_state.messages:
            export_txt = "\n\n".join(
                [f"[{m['role'].upper()}] {m['content']}" for m in st.session_state.messages]
            )
            st.download_button(
                "📥 Export",
                data=export_txt,
                file_name=f"pune_metro_chat_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                mime="text/plain",
                use_container_width=True,
            )

    # Bottom-Left Corner: Live Session Cost Wallet
    st.divider()
    st.markdown("## 💰 Session Cost (₹ INR)")
    session_inr = st.session_state.session_tokens * INR_PER_TOKEN
    c_s1, c_s2 = st.columns(2)
    c_s1.metric("Chat Cost", f"₹{session_inr:.4f}")
    c_s2.metric("Tokens", f"{st.session_state.session_tokens:,}")
    st.caption("Est. AI compute (~₹0.051 / 1K tokens)")

# ---------------------------------------------------------
# Extra CSS Rules for Light Mode Readability
# ---------------------------------------------------------
LIGHT_MODE_FIX = ""
if theme["is_light"]:
    LIGHT_MODE_FIX = f"""
    .stApp, .stApp p, .stApp span, .stApp label, .stApp h1, .stApp h2, .stApp h3,
    [data-testid="stSidebar"] *, [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {{
        color: {theme['text']} !important;
    }}
    [data-testid="stSelectbox"] > div > div {{
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid {theme['border']} !important;
    }}
    [data-testid="stSidebar"] .stAlert p {{
        color: #0f172a !important;
    }}
    """

# ---------------------------------------------------------
# Dynamic CSS + Puneri Pagadi Logo + Animated Trains Background
# ---------------------------------------------------------
ANIMATED_CSS_AND_TRAINS = f"""
<style>
.stApp {{
    background-color: {theme['bg']};
    color: {theme['text']};
}}

header[data-testid="stHeader"] {{
    background: transparent !important;
    height: 2rem !important;
}}

.main .block-container {{
    position: relative;
    z-index: 2;
    padding-top: 1.1rem !important;
}}

/* Sidebar Styling */
[data-testid="stSidebar"] {{
    background: {theme['sidebar_bg']} !important;
    backdrop-filter: blur(14px);
    border-right: 1px solid {theme['border']};
    z-index: 3;
}}

/* High-Visibility Chat Input Box */
[data-testid="stChatInput"] {{
    background-color: {theme['chat_input_bg']} !important;
    border: 2px solid {theme['chat_input_border']} !important;
    border-radius: 16px !important;
    box-shadow: 0 0 18px {theme['border']} !important;
    padding: 4px 8px !important;
}}
[data-testid="stChatInput"] > div {{
    background-color: transparent !important;
}}
[data-testid="stChatInput"] textarea {{
    color: {theme['chat_input_text']} !important;
    font-size: 1rem !important;
}}
[data-testid="stChatInput"] textarea::placeholder {{
    color: {theme['chat_input_placeholder']} !important;
    opacity: 1 !important;
}}
[data-testid="stChatInputSubmitButton"] svg {{
    fill: {theme['accent']} !important;
}}

/* Theme-Aware Buttons & Active Tabs */
.stButton > button {{
    background: {theme['btn_bg']} !important;
    border: 1px solid {theme['border']} !important;
    color: {theme['text']} !important;
    border-radius: 10px !important;
    transition: all 0.2s ease !important;
}}
.stButton > button:hover {{
    border-color: {theme['accent']} !important;
    box-shadow: 0 0 12px {theme['border']} !important;
    transform: translateY(-1px);
}}
button[data-baseweb="tab"] {{
    color: {theme['subtext']} !important;
}}
button[data-baseweb="tab"][aria-selected="true"] {{
    color: {theme['accent']} !important;
    border-bottom-color: {theme['accent']} !important;
    font-weight: 700 !important;
}}

{LIGHT_MODE_FIX}

/* Animated Background Layer */
.metro-bg-stage {{
    position: fixed;
    inset: 0;
    z-index: 0;
    overflow: hidden;
    pointer-events: none;
    opacity: {theme['train_opacity']};
}}

.track-line {{
    position: absolute;
    left: 0;
    width: 100%;
    height: 3px;
}}
.track-purple {{ top: 48%; background: linear-gradient(90deg, transparent, #9333ea, #c084fc, transparent); box-shadow: 0 0 14px #9333ea; }}
.track-aqua   {{ top: 70%; background: linear-gradient(90deg, transparent, #06b6d4, #67e8f9, transparent); box-shadow: 0 0 14px #06b6d4; }}
.track-pink   {{ top: 88%; background: linear-gradient(90deg, transparent, #ec4899, #f9a8d4, transparent); box-shadow: 0 0 16px #ec4899; }}

/* Moving Train 1 (Left to Right - Purple Line) */
.train-ltr {{
    position: absolute;
    top: calc(48% - 44px);
    width: 360px;
    height: 50px;
    background-repeat: no-repeat;
    background-size: contain;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 360 50'%3E%3Crect x='5' y='10' width='320' height='32' rx='10' fill='%23e2e8f0'/%3E%3Cpath d='M315 10 L350 22 Q358 28 355 42 L315 42 Z' fill='%23cbd5e1'/%3E%3Crect x='0' y='32' width='353' height='5' fill='%239333ea'/%3E%3Crect x='20' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='70' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='120' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='170' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='220' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='270' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Ccircle cx='348' cy='34' r='4' fill='%23fde047'/%3E%3C/svg%3E");
    animation: glideRight 18s linear infinite;
}}

/* Moving Train 2 (Right to Left - Pink Line Express) */
.train-rtl {{
    position: absolute;
    top: calc(88% - 44px);
    width: 360px;
    height: 50px;
    background-repeat: no-repeat;
    background-size: contain;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 360 50'%3E%3Crect x='35' y='10' width='320' height='32' rx='10' fill='%23e2e8f0'/%3E%3Cpath d='M45 10 L10 22 Q2 28 5 42 L45 42 Z' fill='%23cbd5e1'/%3E%3Crect x='7' y='32' width='353' height='5' fill='%23ec4899'/%3E%3Crect x='52' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='102' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='152' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='202' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='252' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='302' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Ccircle cx='12' cy='34' r='4' fill='%23fde047'/%3E%3C/svg%3E");
    animation: glideLeft 14s linear infinite;
}}

/* Moving Train 3 (Left to Right - Aqua Line) */
.train-aqua {{
    position: absolute;
    top: calc(70% - 44px);
    width: 330px;
    height: 46px;
    background-repeat: no-repeat;
    background-size: contain;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 360 50'%3E%3Crect x='5' y='10' width='320' height='32' rx='10' fill='%23e2e8f0'/%3E%3Cpath d='M315 10 L350 22 Q358 28 355 42 L315 42 Z' fill='%23cbd5e1'/%3E%3Crect x='0' y='32' width='353' height='5' fill='%2306b6d4'/%3E%3Crect x='20' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='70' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='120' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='170' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='220' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='270' y='16' width='38' height='12' rx='3' fill='%231e293b'/%3E%3Ccircle cx='348' cy='34' r='4' fill='%23fde047'/%3E%3C/svg%3E");
    animation: glideRight 23s linear infinite;
    animation-delay: -7s;
}}

@keyframes glideRight {{
    0%   {{ transform: translateX(-420px); }}
    100% {{ transform: translateX(115vw); }}
}}

@keyframes glideLeft {{
    0%   {{ transform: translateX(115vw); }}
    100% {{ transform: translateX(-420px); }}
}}

/* Hero Banner & Puneri Pagadi Emblem */
.hero-box {{
    background: {theme['hero_grad']};
    border: 1px solid {theme['border']};
    border-radius: 18px;
    padding: 0.95rem 1.5rem;
    margin-bottom: 0.75rem;
    backdrop-filter: blur(12px);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.14);
    animation: fadeSlideIn 0.6s ease-out;
}}

.hero-flex {{
    display: flex;
    align-items: center;
    gap: 18px;
    flex-wrap: wrap;
}}

/* Custom Puneri Pagadi + Pune Metro Emblem Logo */
.pagadi-logo {{
    width: 82px;
    height: 82px;
    flex-shrink: 0;
    border-radius: 18px;
    background-color: rgba(255, 255, 255, 0.12);
    border: 2px solid #f59e0b;
    box-shadow: 0 4px 18px rgba(245, 158, 11, 0.35);
    background-repeat: no-repeat;
    background-position: center;
    background-size: 90%;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 120'%3E%3Cdefs%3E%3ClinearGradient id='pagadiGrad' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0%25' stop-color='%23dc2626'/%3E%3Cstop offset='55%25' stop-color='%23b91c1c'/%3E%3Cstop offset='100%25' stop-color='%23991b1b'/%3E%3C/linearGradient%3E%3C/defs%3E%3C!-- Puneri Pagadi Turra (Gold Feather Plume) --%3E%3Cpath d='M84 30 Q98 10 106 20 Q96 34 86 38 Z' fill='%23fbbf24' stroke='%23f59e0b' stroke-width='1.5'/%3E%3C!-- Puneri Pagadi Main Crown --%3E%3Cpath d='M18 46 Q20 20 55 18 Q92 16 102 38 Q98 52 84 54 L26 54 Q16 54 18 46 Z' fill='url(%23pagadiGrad)' stroke='%23fbbf24' stroke-width='2'/%3E%3C!-- Pagadi Diagonal Pleats & Zari Border --%3E%3Cpath d='M24 44 Q55 30 92 40' stroke='%23fbbf24' stroke-width='3' fill='none'/%3E%3Cpath d='M28 50 Q60 38 90 47' stroke='%23fde047' stroke-width='2' fill='none'/%3E%3Cpath d='M22 54 Q60 48 96 52' stroke='%23f59e0b' stroke-width='3.5' fill='none'/%3E%3C!-- Metro Train Emblem Below Pagadi --%3E%3Crect x='26' y='62' width='68' height='36' rx='9' fill='%23f8fafc' stroke='%230f172a' stroke-width='2'/%3E%3Crect x='34' y='68' width='22' height='12' rx='3' fill='%231e293b'/%3E%3Crect x='64' y='68' width='22' height='12' rx='3' fill='%231e293b'/%3E%3Ccircle cx='38' cy='89' r='3.5' fill='%23fde047'/%3E%3Ccircle cx='82' cy='89' r='3.5' fill='%23fde047'/%3E%3Crect x='50' y='86' width='20' height='5' rx='2' fill='%23ec4899'/%3E%3C!-- Track Base --%3E%3Cpath d='M20 106 L100 106' stroke='%2306b6d4' stroke-width='3.5' stroke-linecap='round'/%3E%3Cpath d='M28 112 L92 112' stroke='%239333ea' stroke-width='3.5' stroke-linecap='round'/%3E%3C/svg%3E");
}}

@keyframes fadeSlideIn {{
    from {{ opacity: 0; transform: translateY(-10px); }}
    to   {{ opacity: 1; transform: translateY(0); }}
}}

.hero-title {{
    font-size: 2.05rem;
    font-weight: 800;
    margin: 0;
    color: {theme['text']};
}}
.hero-sub {{
    color: {theme['subtext']};
    margin-top: 0.3rem;
    font-size: 0.98rem;
}}

/* Line Badges */
.badge-row {{
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 0.85rem;
}}
.line-badge {{
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 600;
    color: #ffffff !important;
    transition: transform 0.2s ease;
}}
.line-badge:hover {{ transform: scale(1.05); }}
.purple {{ background: rgba(147, 51, 234, 0.90); border: 1px solid #c084fc; }}
.aqua   {{ background: rgba(6, 182, 212, 0.90); border: 1px solid #67e8f9; }}
.pink   {{ background: rgba(236, 72, 153, 0.90); border: 1px solid #f9a8d4; }}

/* Glassmorphic Chat Messages & Info Cards */
[data-testid="stChatMessage"] {{
    background: {theme['card_bg']} !important;
    border: 1px solid {theme['border']};
    border-radius: 15px;
    padding: 0.9rem 1.1rem;
    backdrop-filter: blur(10px);
}}

.info-card {{
    background: {theme['card_bg']};
    border: 1px solid {theme['border']};
    border-radius: 16px;
    padding: 1.2rem;
    backdrop-filter: blur(10px);
    height: 100%;
}}
</style>

<div class="metro-bg-stage">
<div class="track-line track-purple"></div>
<div class="track-line track-aqua"></div>
<div class="track-line track-pink"></div>
<div class="train-ltr"></div>
<div class="train-aqua"></div>
<div class="train-rtl"></div>
</div>
"""
st.markdown(ANIMATED_CSS_AND_TRAINS, unsafe_allow_html=True)

# ---------------------------------------------------------
# Hero Header with Puneri Pagadi + Pune Metro Logos
# ---------------------------------------------------------
metro_logo_html = (
    f'<img src="{METRO_LOGO_URI}" style="height:82px;width:82px;object-fit:contain;border-radius:16px;background:rgba(255,255,255,0.92);padding:6px;border:2px solid #06b6d4;box-shadow:0 4px 16px rgba(6,182,212,0.35);" alt="Pune Metro Logo"/>'
    if METRO_LOGO_URI
    else '<div class="pagadi-logo" title="Pune Metro Puneri Pagadi Emblem"></div>'
)
pagadi_logo_html = (
    f'<img src="{PAGADI_LOGO_URI}" style="height:82px;width:auto;max-width:210px;object-fit:contain;border-radius:16px;background:rgba(255,255,255,0.94);padding:6px 10px;border:2px solid #f59e0b;box-shadow:0 4px 16px rgba(245,158,11,0.38);margin-left:auto;" alt="Puneri Pagadi Logo"/>'
    if PAGADI_LOGO_URI
    else ""
)

st.markdown(
    f"""
<div class="hero-box">
<div class="hero-flex" style="justify-content: space-between;">
<div style="display:flex;align-items:center;gap:18px;flex-wrap:nowrap;">
{metro_logo_html}
<div>
<div class="hero-title">Pune Metro AI Commuter Buddy</div>
<div class="hero-sub">Puneri Smart Transit Guide • Instant Routes, Pink Line Info, Fares, Rules & Live ₹ INR Cost</div>
<div class="badge-row">
<span class="line-badge purple">🟣 Purple Line: PCMC – Swargate (17.5 km)</span>
<span class="line-badge aqua">🩵 Aqua Line: Vanaz – Ramwadi (15.7 km)</span>
<span class="line-badge pink">🩷 Pink Line: District Court – Hinjawadi Phase 3 (23.3 km)</span>
</div>
</div>
</div>
{pagadi_logo_html}
</div>
</div>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 3 Main Tabs
# ---------------------------------------------------------
tab_chat, tab_network, tab_logs = st.tabs([
    "💬 Commuter Chat",
    "🗺️ Network & Lines Guide",
    "📊 Live Telemetry & ₹ Cost",
])

# === TAB 1: COMMUTER CHAT ===
with tab_chat:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"], avatar="🧑‍💼" if msg["role"] == "user" else "🚇"):
            st.markdown(msg["content"])
            if msg.get("meta"):
                st.caption(msg["meta"])

    prompt = st.chat_input("Ask anything about Pune Metro routes, Pink Line, WhatsApp tickets, fares, or bicycle rules...")
    if "pending_prompt" in st.session_state:
        prompt = st.session_state.pop("pending_prompt")

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="🧑‍💼"):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar="🚇"):
            with st.spinner("🚅 Finding the best Pune Metro route for you..."):
                try:
                    resp = requests.post(
                        f"{API_BASE_URL}/query",
                        json={"query": prompt, "top_k": 4},
                        timeout=30,
                    )
                    resp.raise_for_status()
                    data = resp.json()

                    answer = data["answer"]
                    tokens = data.get("tokens_used", 0)
                    cost_inr = tokens * INR_PER_TOKEN
                    sources = ", ".join(data.get("sources", []))

                    st.session_state.session_tokens += tokens
                    st.session_state.session_queries += 1

                    meta_text = (
                        f"📄 **Sources:** {sources}  |  "
                        f"⏱️ **Latency:** {data['latency_ms']} ms  |  "
                        f"🪙 **Tokens:** {tokens}  |  "
                        f"💰 **Cost:** ₹{cost_inr:.4f}"
                    )

                    st.markdown(answer)
                    st.caption(meta_text)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer, "meta": meta_text}
                    )
                except Exception as e:
                    st.error(f"Error calling backend service: {e}")

# === TAB 2: NETWORK & LINES GUIDE ===
with tab_network:
    st.subheader("🚆 Pune Metro 3-Corridor Network Overview")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="info-card">
                <h3>🟣 Purple Line (Line 1)</h3>
                <p><b>Route:</b> PCMC Bhavan ➔ Swargate</p>
                <p><b>Length:</b> ~17.5 km (14 Stations)</p>
                <p><b>Key Stops:</b> PCMC, Bhosari, Shivajinagar, <b>District Court</b>, Mandai, Swargate</p>
                <p><b>Type:</b> Elevated + Underground (Shivajinagar–Swargate)</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="info-card">
                <h3>🩵 Aqua Line (Line 2)</h3>
                <p><b>Route:</b> Vanaz ➔ Ramwadi</p>
                <p><b>Length:</b> ~15.7 km (16 Stations)</p>
                <p><b>Key Stops:</b> Vanaz, Nal Stop, Deccan, PMC, <b>District Court</b>, Pune Railway Station, Kalyani Nagar, Ramwadi</p>
                <p><b>Type:</b> Fully Elevated</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            """
            <div class="info-card">
                <h3>🩷 Pink Line (Line 3)</h3>
                <p><b>Route:</b> District Court ➔ Hinjawadi Phase 3 (Megapolis)</p>
                <p><b>Length:</b> ~23.3 km (23 Stations)</p>
                <p><b>Key Stops:</b> <b>District Court</b>, Shivajinagar, Pune University, Baner, Balewadi Stadium, Wakad, Wipro Circle, Hinjawadi Phase 1–3</p>
                <p><b>Type:</b> Fully Elevated (PMRDA PPP)</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.info("🔄 **Mega Interchange Hub:** **District Court (Civil Court)** connects all three corridors (Purple, Aqua & Pink Lines). Timings: **6:00 AM – 10:00 PM** daily | WhatsApp Ticket: **+91 94201 01990**")

# === TAB 3: LIVE TELEMETRY & INR COST ===
with tab_logs:
    st.subheader("📊 Live Commuter Telemetry & Spend (`query_logs`)")
    if st.button("🔄 Refresh Telemetry"):
        st.rerun()

    try:
        logs_resp = requests.get(f"{API_BASE_URL}/logs?limit=50", timeout=5)
        logs_resp.raise_for_status()
        logs_data = logs_resp.json()

        if logs_data:
            total_queries = len(logs_data)
            avg_latency = sum(r["latency_ms"] for r in logs_data) / total_queries
            total_tokens = sum(r["tokens_used"] for r in logs_data)
            total_inr = total_tokens * INR_PER_TOKEN

            for r in logs_data:
                r["cost_inr"] = f"₹{r['tokens_used'] * INR_PER_TOKEN:.4f}"

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Total Logged Queries", total_queries)
            k2.metric("Avg Latency", f"{avg_latency:.1f} ms")
            k3.metric("Total Tokens", f"{total_tokens:,}")
            k4.metric("Total Spend (₹ INR)", f"₹{total_inr:.4f}")

            st.dataframe(logs_data, use_container_width=True)
        else:
            st.info("No queries logged yet. Ask a question in the Commuter Chat tab!")
    except Exception as e:
        st.warning(f"Could not fetch logs from backend: {e}")
