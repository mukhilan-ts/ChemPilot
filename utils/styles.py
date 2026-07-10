"""
utils/styles.py — ChemPilot shared CSS & sidebar
Single source of truth. No wildcards, no bleed, no blur/filter.
"""

import streamlit as st

PAGE_ACCENTS = {
    "home":      "#4fc3f7",
    "flowsheet": "#4fc3f7",
    "balance":   "#26a69a",
    "yield":     "#ab47bc",
    "assistant": "#66bb6a",
}


def inject_base_css(accent: str = "#4fc3f7") -> None:
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Share+Tech+Mono&family=Exo+2:wght@300;400;600&display=swap');

html {{ background-color: #070b14; }}
body {{ background-color: #070b14; color: #c8d8e8; font-family: 'Exo 2', sans-serif; }}
.stApp {{ background-color: #070b14; }}
.main .block-container {{
    background-color: #070b14; color: #c8d8e8;
    padding-top: 1.5rem; padding-bottom: 1rem; max-width: 100%;
}}

/* Hide Streamlit chrome */
[data-testid="stSidebarNav"] {{ display:none !important; visibility:hidden !important; height:0 !important; overflow:hidden !important; }}
#MainMenu {{ visibility: hidden; }}
footer    {{ visibility: hidden; }}
header    {{ visibility: hidden; }}

/* Sidebar */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #06090f 0%, #0a0f1e 40%, #0d1528 100%);
    border-right: 1px solid #162035;
    width: 280px !important;
    min-width: 280px !important;
    max-width: 280px !important;
}}
[data-testid="stSidebar"] > div:first-child {{
    width: 280px !important;
    background: transparent;
}}
[data-testid="stSidebarContent"] {{
    padding-top: 0.5rem;
}}
section[data-testid="stSidebar"][aria-expanded="true"] {{
    width: 280px !important;
    min-width: 280px !important;
    max-width: 280px !important;
}}

/* Sidebar nav link styling */
[data-testid="stSidebar"] .stPageLink a,
[data-testid="stSidebar"] a {{
    color: #5a8aa8 !important;
    text-decoration: none;
    font-family: 'Exo 2', sans-serif;
    font-size: 0.88rem;
    transition: color 0.2s;
}}
[data-testid="stSidebar"] .stPageLink a:hover,
[data-testid="stSidebar"] a:hover {{
    color: #4fc3f7 !important;
}}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {{
    color: #5a8aa8;
    font-family: 'Exo 2', sans-serif;
}}

/* Inputs */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea {{
    background-color: #0a1220; border: 1px solid #1e3a5f;
    border-radius: 6px; color: #c8d8e8; font-family: 'Exo 2', sans-serif;
}}
.stTextInput input:focus, .stNumberInput input:focus {{
    border-color: {accent}; box-shadow: 0 0 0 1px {accent}30;
}}
.stSelectbox > div > div, .stMultiSelect > div > div {{
    background-color: #0a1220; border: 1px solid #1e3a5f; color: #c8d8e8;
}}

/* Buttons */
.stButton button {{
    background: linear-gradient(135deg, #0d2040, #0a1628);
    color: {accent}; border: 1px solid {accent}60;
    border-radius: 8px; font-family: 'Exo 2', sans-serif;
    font-size: 0.84rem; letter-spacing: 1px;
    transition: background 0.2s, box-shadow 0.2s, border-color 0.2s;
    padding: 0.45rem 1rem;
}}
.stButton button:hover {{
    background: linear-gradient(135deg, #142840, #0d2040);
    box-shadow: 0 0 14px {accent}30; border-color: {accent};
}}
.stButton button[kind="primary"] {{
    background: linear-gradient(135deg, #0d2040, #082040);
    border-color: {accent}; color: {accent};
}}

/* Sliders */
.stSlider .st-bx {{ background-color: {accent}; }}

/* DataFrames */
.stDataFrame, .dataframe {{
    background-color: #0a1220; color: #c8d8e8;
    border: 1px solid #1e3a5f; border-radius: 8px;
}}

/* Expanders */
.streamlit-expanderHeader {{
    background-color: #0a1220; color: {accent};
    border: 1px solid #1e3a5f; border-radius: 8px;
    font-family: 'Exo 2', sans-serif;
}}
.streamlit-expanderContent {{
    background-color: #070b14; border: 1px solid #1e3a5f;
}}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {{
    background-color: #0a1220; border-bottom: 1px solid #1e3a5f; gap: 4px;
}}
.stTabs [data-baseweb="tab"] {{
    background-color: transparent; color: #4a7a9b;
    font-family: 'Share Tech Mono', monospace; font-size: 0.82rem;
    letter-spacing: 1px; border-radius: 6px 6px 0 0; padding: 8px 18px;
}}
.stTabs [aria-selected="true"] {{
    background-color: #0d2040; color: {accent}; border-bottom: 2px solid {accent};
}}

/* Alerts */
.stAlert {{
    background-color: #0a1220; border: 1px solid #1e3a5f;
    border-radius: 8px; color: #c8d8e8;
}}

/* Toggle/checkbox */
.stCheckbox label, .stToggle label {{ color: #c8d8e8; font-family: 'Exo 2', sans-serif; }}

/* Spinner */
.stSpinner > div {{ border-top-color: {accent} !important; }}

/* Divider */
hr {{ border-color: #1a2d40; margin: 12px 0; }}

/* Scrollbar */
::-webkit-scrollbar {{ width: 5px; height: 5px; }}
::-webkit-scrollbar-track {{ background: #070b14; }}
::-webkit-scrollbar-thumb {{ background: #1a2d40; border-radius: 3px; }}
::-webkit-scrollbar-thumb:hover {{ background: {accent}; }}

/* ── Shared component classes ── */
.cp-page-title {{
    font-family: 'Orbitron', monospace; font-size: 1.7rem; font-weight: 900;
    letter-spacing: 3px; margin-bottom: 4px; line-height: 1.2;
}}
.cp-section-title {{
    font-family: 'Orbitron', monospace; font-size: 0.82rem; color: {accent};
    letter-spacing: 3px; text-transform: uppercase;
    border-bottom: 1px solid #1a2d40; padding-bottom: 7px; margin: 20px 0 14px 0;
}}
.cp-card {{
    background: linear-gradient(135deg, #0a1220, #0d1a2e);
    border: 1px solid #1e3a5f; border-radius: 12px; padding: 20px 24px;
}}
.cp-metric-card {{
    background: linear-gradient(135deg, #0a1220, #0d1a2e);
    border: 1px solid #1e3a5f; border-radius: 10px;
    padding: 16px 12px; text-align: center;
}}
.cp-metric-num {{
    font-family: 'Orbitron', monospace; font-size: 1.7rem;
    font-weight: 700; color: {accent};
}}
.cp-metric-label {{
    font-size: 0.68rem; color: #3a6a8a; letter-spacing: 1px;
    text-transform: uppercase; font-family: 'Share Tech Mono', monospace; margin-top: 4px;
}}
.cp-formula {{
    background: #0a0f1e; border: 1px solid #1a2d40; border-radius: 6px;
    padding: 9px 14px; font-family: 'Share Tech Mono', monospace;
    font-size: 0.81rem; color: #7ecfff; margin: 5px 0; display: block;
}}
</style>
""", unsafe_allow_html=True)


def sidebar_nav(active: str = "") -> None:
    """Render the branded sidebar. Call inside `with st.sidebar:`."""
    # Logo
    st.markdown("""
    <div style="padding: 18px 0 22px 0; text-align: center; border-bottom: 1px solid #162035; margin-bottom: 18px;">
        <div style="font-family:'Orbitron',monospace; font-size:1.35rem; font-weight:900;
                    background:linear-gradient(90deg,#4fc3f7,#00e5ff);
                    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                    letter-spacing:4px;">⚗ CHEMPILOT</div>
        <div style="font-family:'Share Tech Mono',monospace; font-size:0.62rem;
                    color:#2a4a6a; letter-spacing:3px; margin-top:4px;">
            PROCESS DESIGN SUITE
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Nav section label
    st.markdown("""
    <div style="font-family:'Share Tech Mono',monospace; font-size:0.65rem;
                color:#2a4a6a; letter-spacing:3px; padding: 0 4px 8px 4px;">
        NAVIGATION
    </div>""", unsafe_allow_html=True)

    nav_items = [
        ("app.py",                      "🏠", "Home"),
        ("pages/Flowsheet_Builder.py",  "🔷", "Flowsheet Builder"),
        ("pages/Material_Balance.py",   "⚖️", "Material Balance"),
        ("pages/Yield_Prediction.py",   "📈", "Yield Prediction"),
        ("pages/AI_Assistant.py",       "🤖", "AI Assistant"),
    ]
    for path, icon, label in nav_items:
        st.page_link(path, label=f"{icon}  {label}")

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.markdown("""<div style="border-top:1px solid #162035; margin: 0 0 14px 0;"></div>""",
                unsafe_allow_html=True)