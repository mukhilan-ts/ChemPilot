"""
app.py – ChemPilot Home / Dashboard
Single-screen product landing page. Cards navigate via query-param + st.switch_page.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
from utils.styles import inject_base_css, sidebar_nav

st.set_page_config(
    page_title="ChemPilot – AI Process Design Assistant",
    page_icon="⚗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_base_css(accent="#4fc3f7")

with st.sidebar:
    sidebar_nav(active="home")

st.markdown("""
<style>
.main .block-container { padding-top: 0.8rem !important; padding-bottom: 0.4rem !important; }

/* Hero */
.hero {
    background: linear-gradient(135deg, #06090f 0%, #09142a 50%, #0d1f3d 100%);
    border: 1px solid #1a3050;
    border-radius: 18px;
    padding: 34px 42px 26px 42px;
    margin-bottom: 18px;
    position: relative;
    overflow: hidden;
}
.hero-glow {
    position:absolute; top:-50%; left:-30%; width:160%; height:200%;
    background: radial-gradient(ellipse at 60% 35%, rgba(0,100,200,0.06) 0%, transparent 60%);
    pointer-events:none;
}
.hero-eyebrow {
    font-family:'Share Tech Mono',monospace; font-size:0.68rem;
    color:#2a5a7a; letter-spacing:4px; margin-bottom:10px;
    text-transform:uppercase;
}
.hero-title {
    font-family:'Orbitron',monospace; font-size:2.8rem; font-weight:900;
    background:linear-gradient(90deg,#4fc3f7 0%,#00e5ff 50%,#7dd8f8 100%);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    letter-spacing:5px; margin:0 0 8px 0; line-height:1.05;
}
.hero-desc {
    color:#6a94ad; font-size:0.93rem; max-width:640px;
    line-height:1.65; font-weight:300; margin-bottom:18px;
}
.hero-badges { display:flex; flex-wrap:wrap; gap:8px; }
.hero-badge {
    background:rgba(79,195,247,0.07); border:1px solid rgba(79,195,247,0.25);
    border-radius:20px; padding:4px 14px;
    font-family:'Share Tech Mono',monospace; font-size:0.67rem;
    color:#4fc3f7; letter-spacing:1px;
}
.hero-rule {
    position:absolute; right:42px; top:50%; transform:translateY(-50%);
    text-align:right;
}
.hero-version {
    font-family:'Share Tech Mono',monospace; font-size:0.65rem;
    color:#1a3550; letter-spacing:2px;
}

/* Stats */
.stat-box {
    background:linear-gradient(135deg,#090e1a,#0c1424);
    border:1px solid #162035; border-radius:10px;
    padding:14px 8px; text-align:center;
}
.stat-num {
    font-family:'Orbitron',monospace; font-size:1.55rem;
    color:#00e5ff; font-weight:700; line-height:1;
}
.stat-label {
    font-size:0.62rem; color:#2a4a6a; letter-spacing:1.5px;
    text-transform:uppercase; font-family:'Share Tech Mono',monospace; margin-top:5px;
}

/* PS cards */
.ps-card {
    background:linear-gradient(135deg,#090e1a,#0c1424);
    border-radius:12px; padding:18px 20px; border-left:3px solid;
}
.ps-card.problem { border-color:#c0392b; }
.ps-card.solution { border-color:#1a7a6a; }
.ps-card-title {
    font-family:'Orbitron',monospace; font-size:0.72rem;
    letter-spacing:2px; margin-bottom:10px; text-transform:uppercase;
}
.ps-card.problem .ps-card-title { color:#e57373; }
.ps-card.solution .ps-card-title { color:#4db6ac; }
.ps-card ul { padding-left:15px; color:#4a7a98; line-height:1.85; font-size:0.84rem; margin:0; }

/* Section heading */
.sec-head {
    font-family:'Orbitron',monospace; font-size:0.72rem; color:#1e4060;
    letter-spacing:4px; text-transform:uppercase;
    border-bottom:1px solid #0e1e2e; padding-bottom:7px; margin:0 0 14px 0;
}

/* Nav cards */
.nav-card {
    display:block; width:100%; box-sizing:border-box;
    background:linear-gradient(155deg, #090e1a 0%, #0c1424 60%, #0e1930 100%);
    border:1px solid #162035; border-radius:14px;
    padding:26px 18px 22px 18px; text-align:center; cursor:pointer;
    text-decoration:none !important; color:inherit !important;
    transition: border-color 0.22s ease, box-shadow 0.22s ease, transform 0.18s ease;
    position:relative; overflow:hidden;
}
.nav-card:hover {
    border-color: var(--ac);
    box-shadow: 0 0 28px var(--gw), 0 8px 28px rgba(0,0,0,0.5);
    transform: translateY(-5px) scale(1.018);
    text-decoration:none !important;
}
.nav-card::before {
    content:''; position:absolute; inset:0;
    background: radial-gradient(ellipse at 50% -10%, var(--gw) 0%, transparent 65%);
    pointer-events:none; opacity:0; transition:opacity 0.22s ease;
}
.nav-card:hover::before { opacity:1; }
.nav-icon  { font-size:2rem; display:block; margin-bottom:12px; line-height:1; }
.nav-title {
    font-family:'Orbitron',monospace; font-size:0.72rem;
    color:var(--ac); letter-spacing:2.5px; margin-bottom:9px; text-transform:uppercase;
}
.nav-desc  { color:#3a6278; font-size:0.80rem; line-height:1.55; margin-bottom:15px; }
.nav-cta   {
    font-family:'Share Tech Mono',monospace; font-size:0.68rem; color:var(--ac);
    letter-spacing:1.5px; border:1px solid var(--ac); border-radius:20px;
    padding:5px 16px; display:inline-block; transition:background 0.18s ease;
}
.nav-card:hover .nav-cta { background:var(--gw); }
</style>
""", unsafe_allow_html=True)

# ── Query-param routing ───────────────────────────────────────────────────────
PAGE_MAP = {
    "flowsheet": "pages/Flowsheet_Builder.py",
    "balance":   "pages/Material_Balance.py",
    "yield":     "pages/Yield_Prediction.py",
    "assistant": "pages/AI_Assistant.py",
}
nav = st.query_params.get("nav", None)
if nav in PAGE_MAP:
    st.switch_page(PAGE_MAP[nav])

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-glow"></div>
  <div class="hero-eyebrow">// CHEMICAL ENGINEERING INTELLIGENCE PLATFORM //</div>
  <div class="hero-title">CHEMPILOT</div>
  <div class="hero-desc">
    Intelligent process design for chemical engineering students, junior engineers, and refinery
    trainees. Build flowsheets, calculate mass balances, predict yields, and query an AI
    knowledge assistant — all in one platform.
  </div>
  <div class="hero-badges">
    <span class="hero-badge">⚗️ PROCESS FLOW DIAGRAMS</span>
    <span class="hero-badge">⚖️ MATERIAL BALANCE</span>
    <span class="hero-badge">📈 YIELD PREDICTION</span>
    <span class="hero-badge">🤖 AI KNOWLEDGE BASE</span>
    <span class="hero-badge">🏭 REFINERY PROCESSES</span>
  </div>
  <div class="hero-rule">
    <div class="hero-version">VERSION 1.0</div>
    <div class="hero-version" style="margin-top:4px;">HACKATHON BUILD</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Stats ─────────────────────────────────────────────────────────────────────
for col, (n, l) in zip(
    st.columns(5, gap="small"),
    [("7","Equipment Types"),("4","Core Modules"),("10+","Process Topics"),("ML","Yield Model"),("AI","Knowledge Base")]
):
    with col:
        st.markdown(f'<div class="stat-box"><div class="stat-num">{n}</div><div class="stat-label">{l}</div></div>',
                    unsafe_allow_html=True)

st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

# ── Problem / Solution ────────────────────────────────────────────────────────
st.markdown('<div class="sec-head">// PROBLEM &amp; SOLUTION</div>', unsafe_allow_html=True)
c1, c2 = st.columns(2, gap="medium")
with c1:
    st.markdown("""<div class="ps-card problem">
        <div class="ps-card-title">⚠️ The Problem</div>
        <ul>
            <li>No affordable PFD tool built for learning contexts</li>
            <li>Mass balance calculations are tedious and error-prone by hand</li>
            <li>Aspen/HYSYS cost thousands and have steep learning curves</li>
            <li>No unified platform for flowsheets, balances and AI tutoring</li>
            <li>Refinery trainees lack interactive process knowledge tools</li>
        </ul>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown("""<div class="ps-card solution">
        <div class="ps-card-title">✅ ChemPilot Solution</div>
        <ul>
            <li>PFD builder with real engineering equipment symbols</li>
            <li>Automated balance with closure validation, Sankey &amp; recycle</li>
            <li>ML yield prediction via Random Forest with confidence intervals</li>
            <li>AI assistant over a curated ChemEng knowledge base</li>
            <li>Free, browser-based — zero installation required</li>
        </ul>
    </div>""", unsafe_allow_html=True)

st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

# ── Navigation cards ──────────────────────────────────────────────────────────
st.markdown('<div class="sec-head">// SELECT A MODULE</div>', unsafe_allow_html=True)

CARDS = [
    ("flowsheet","🔷","Flowsheet Builder",
     "Build Process Flow Diagrams with engineered PFD symbols, stream tables, equipment datasheets and design recommendations.",
     "OPEN BUILDER →","#4fc3f7","rgba(79,195,247,0.10)"),
    ("balance","⚖️","Material Balance",
     "Steady-state mass balance with closure validation, Sankey diagrams, product split controls and recycle loop analysis.",
     "OPEN BALANCE →","#26a69a","rgba(38,166,154,0.10)"),
    ("yield","📈","Yield Prediction",
     "ML-powered yield forecasting using Random Forest. Feature importance, temperature sensitivity and confidence intervals.",
     "OPEN PREDICTOR →","#ab47bc","rgba(171,71,188,0.10)"),
    ("assistant","🤖","AI Assistant",
     "Ask any chemical engineering question — equipment, refinery units, process safety, engineering concepts and formulas.",
     "OPEN ASSISTANT →","#66bb6a","rgba(102,187,106,0.10)"),
]
for col, (key, icon, title, desc, cta, ac, gw) in zip(st.columns(4, gap="medium"), CARDS):
    with col:
        st.markdown(f"""
        <a class="nav-card" href="?nav={key}" style="--ac:{ac};--gw:{gw};" target="_self">
            <span class="nav-icon">{icon}</span>
            <div class="nav-title">{title}</div>
            <div class="nav-desc">{desc}</div>
            <span class="nav-cta">{cta}</span>
        </a>""", unsafe_allow_html=True)