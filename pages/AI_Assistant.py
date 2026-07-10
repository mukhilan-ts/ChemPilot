"""
pages/AI_Assistant.py – ChemPilot AI Chemical Engineering Assistant
Deduplication: pending_query processed once then cleared. No duplicate messages.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import re, json
import streamlit as st
from datetime import datetime
from utils.styles import inject_base_css, sidebar_nav

st.set_page_config(page_title="ChemPilot – AI Assistant", page_icon="🤖",
                   layout="wide", initial_sidebar_state="expanded")
inject_base_css(accent="#66bb6a")

st.markdown("""
<style>
.chat-user {
    background:linear-gradient(135deg,#091520,#0c1e35);
    border:1px solid #1a3050; border-radius:14px 14px 4px 14px;
    padding:13px 17px; margin:8px 0; margin-left:18%;
    color:#c8d8e8; font-size:0.90rem; line-height:1.6;
}
.chat-assistant {
    background:linear-gradient(135deg,#091509,#0c1e0c);
    border:1px solid #1a3a1a; border-radius:14px 14px 14px 4px;
    padding:15px 19px; margin:8px 0; margin-right:8%;
    color:#c8d8e8; font-size:0.90rem; line-height:1.7;
}
.chat-meta      { font-family:'Share Tech Mono',monospace; font-size:0.68rem; color:#1a4a20; margin-bottom:7px; }
.chat-user-meta { font-family:'Share Tech Mono',monospace; font-size:0.68rem; color:#1a3050; margin-bottom:7px; text-align:right; }
.resp-title     { font-family:'Orbitron',monospace; font-size:0.74rem; color:#66bb6a; letter-spacing:2px; margin:10px 0 5px 0; }
.param-chip     { display:inline-block; background:rgba(102,187,106,0.08); border:1px solid #1a3a1a;
                  border-radius:5px; padding:2px 9px; font-size:0.78rem; color:#4a8050; margin:2px; }
.formula-mono   { background:#090e14; border:1px solid #1a2d40; border-radius:6px;
                  padding:7px 13px; font-family:'Share Tech Mono',monospace;
                  font-size:0.78rem; color:#7ecfff; margin:3px 0; display:block; }
.source-badge   { background:rgba(102,187,106,0.06); border:1px solid #1a3a1a; border-radius:7px;
                  padding:3px 11px; font-family:'Share Tech Mono',monospace;
                  font-size:0.68rem; color:#2a5a30; display:inline-block; margin-top:7px; }
</style>
""", unsafe_allow_html=True)

# ── Knowledge base ─────────────────────────────────────────────────────────────
KB_PATH = os.path.join(os.path.dirname(__file__), "..", "knowledge_base", "chemical_engineering.json")
with open(KB_PATH, "r", encoding="utf-8") as f:
    KB = json.load(f)
def flatten_kb(kb):
    out = []
    for section, items in kb.items():
        for key, info in items.items():
            out.append({"key":key,"section":section,"data":info,
                        "keywords":[kw.lower() for kw in info.get("keywords",[])],
                        "title":info.get("title",key)})
    return out

KB_ENTRIES = flatten_kb(KB)

def tokenize(text):
    return re.findall(r'\b\w+\b', text.lower())

def search_kb(query, top_k=2):
    qt = set(tokenize(query))
    scored = []
    for e in KB_ENTRIES:
        kw    = set(e["keywords"])
        title = set(tokenize(e["title"]))
        score = len(qt & kw) + len(qt & title)*2 + (3 if e["key"] in query.lower() else 0)
        if score > 0:
            scored.append((score, e))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [e for _, e in scored[:top_k]]

def format_response(results, query):
    if not results:
        topics = " ".join(f'<span class="param-chip">{e["data"].get("title",e["key"])}</span>'
                          for e in KB_ENTRIES[:12])
        return (f'<p style="color:#c8d8e8;">No specific match for <em>"{query}"</em>. Try asking about:</p>'
                f'<div style="margin:8px 0;">{topics}</div>')

    p = results[0]; data = p["data"]; section = p["section"]
    title = data.get("title", p["key"].replace("_"," ").title())
    h = [f'<div class="resp-title">📖 {title.upper()}</div>']

    defn = data.get("definition","")
    if defn:
        h.append(f'<p style="color:#c8d8e8;margin:0 0 10px 0;line-height:1.7;">{defn}</p>')

    if section == "equipment":
        types = data.get("types",[])
        if types:
            h.append('<div class="resp-title">TYPES</div><div>')
            h += [f'<span class="param-chip">{t}</span>' for t in types]
            h.append('</div>')
        params = data.get("key_parameters",{})
        if params:
            h.append('<div class="resp-title">KEY PARAMETERS</div>'
                     '<table style="width:100%;border-collapse:collapse;font-size:0.83rem;">')
            for i,(k,v) in enumerate(list(params.items())[:5]):
                bg = "rgba(102,187,106,0.03)" if i%2==0 else "transparent"
                h.append(f'<tr style="background:{bg};"><td style="padding:5px 10px;color:#66bb6a;'
                         f'font-family:Share Tech Mono,monospace;font-size:0.74rem;width:30%;">{k}</td>'
                         f'<td style="padding:5px 10px;color:#5a8870;">{v}</td></tr>')
            h.append('</table>')
        eqs = data.get("design_equations",{})
        if eqs:
            h.append('<div class="resp-title">KEY EQUATIONS</div>')
            h += [f'<code class="formula-mono">{l}: &nbsp;{f}</code>' for l,f in list(eqs.items())[:3]]
        apps = data.get("industrial_applications",[])
        if apps:
            h.append('<div class="resp-title">INDUSTRIAL APPLICATIONS</div><div>')
            h += [f'<span class="param-chip">▸ {a}</span>' for a in apps[:5]]
            h.append('</div>')
        safety = data.get("safety_considerations","")
        if safety:
            h.append(f'<div style="background:rgba(239,83,80,0.05);border:1px solid #3a1a1a;'
                     f'border-left:3px solid #ef5350;border-radius:6px;padding:9px 13px;'
                     f'margin-top:10px;font-size:0.83rem;color:#7a3030;">'
                     f'<b>⚠️ SAFETY:</b> {safety}</div>')

    elif section == "processes":
        feed = data.get("feed","")
        if feed:
            h.append(f'<div style="margin:7px 0;"><span style="color:#66bb6a;font-family:Share Tech Mono,'
                     f'monospace;font-size:0.74rem;">FEED: </span>'
                     f'<span style="color:#5a8870;font-size:0.83rem;">{feed}</span></div>')
        products = data.get("products",[])
        if products:
            h.append('<div class="resp-title">PRODUCTS</div><div>')
            h += [f'<span class="param-chip">{p}</span>' for p in products]
            h.append('</div>')
        key_sec = data.get("key_sections", data.get("key_reactions",{}))
        if key_sec:
            lbl = "KEY SECTIONS" if "key_sections" in data else "KEY REACTIONS"
            h.append(f'<div class="resp-title">{lbl}</div>'
                     f'<table style="width:100%;border-collapse:collapse;font-size:0.82rem;">')
            for i,(k,v) in enumerate(list(key_sec.items())[:4]):
                bg = "rgba(102,187,106,0.03)" if i%2==0 else "transparent"
                h.append(f'<tr style="background:{bg};"><td style="padding:5px 10px;color:#66bb6a;'
                         f'font-family:Share Tech Mono,monospace;font-size:0.74rem;width:30%;'
                         f'vertical-align:top;">{k}</td>'
                         f'<td style="padding:5px 10px;color:#5a8870;">{v}</td></tr>')
            h.append('</table>')
        ops = data.get("operating_conditions",{})
        if ops:
            h.append('<div class="resp-title">OPERATING CONDITIONS</div><div>')
            h += [f'<span class="param-chip">{k}: {v}</span>' for k,v in ops.items()]
            h.append('</div>')
        imp = data.get("importance","")
        if imp:
            h.append(f'<div style="background:rgba(102,187,106,0.05);border:1px solid #1a3a1a;'
                     f'border-radius:6px;padding:9px 13px;margin-top:10px;'
                     f'font-size:0.86rem;color:#4a7050;">💡 {imp}</div>')

    concepts = data.get("key_concepts",{})
    if concepts and section not in ["equipment","processes"]:
        h.append('<div class="resp-title">KEY CONCEPTS</div>')
        for k,v in list(concepts.items())[:5]:
            h.append(f'<div style="margin:4px 0;"><span style="color:#66bb6a;font-family:Share Tech Mono,'
                     f'monospace;font-size:0.74rem;">{k}: </span>'
                     f'<span style="color:#5a8870;font-size:0.83rem;">{v}</span></div>')

    if len(results) > 1:
        rel = results[1]["data"].get("title", results[1]["key"])
        h.append(f'<div style="margin-top:12px;font-size:0.80rem;color:#1e3a20;">Also see: '
                 f'<span style="color:#66bb6a;">{rel}</span></div>')

    h.append(f'<div style="margin-top:10px;">'
             f'<span class="source-badge">📚 ChemPilot KB · {section.upper()} · {title}</span></div>')
    return "".join(h)


# ── Welcome message (constant) ─────────────────────────────────────────────────
WELCOME = {
    "role": "assistant",
    "content": (
        '<p style="color:#c8d8e8;">👋 Welcome to <b style="color:#66bb6a;">ChemPilot AI Assistant</b>.</p>'
        '<p style="color:#5a8870;">I can answer questions about:</p>'
        '<div style="margin:8px 0;">'
        '<span class="param-chip">🔥 Furnace</span>'
        '<span class="param-chip">⚗️ Reactor</span>'
        '<span class="param-chip">🫧 Separator</span>'
        '<span class="param-chip">🏗️ Distillation Column</span>'
        '<span class="param-chip">♨️ Heat Exchanger</span>'
        '<span class="param-chip">🔄 Pump</span>'
        '<span class="param-chip">💨 Compressor</span>'
        '<span class="param-chip">🏭 FCCU</span>'
        '<span class="param-chip">⚙️ CCRU</span>'
        '<span class="param-chip">🛢️ Hydrotreating</span>'
        '<span class="param-chip">🔬 SRU / PRU</span>'
        '<span class="param-chip">⚖️ Material Balance</span>'
        '<span class="param-chip">🔒 Process Safety</span>'
        '</div>'
        '<p style="color:#1e4a20;font-size:0.83rem;">'
        'Try: <em>"What is FCCU?"</em> · <em>"Explain material balance"</em> · '
        '<em>"Key parameters of a distillation column?"</em></p>'
    ),
    "time": "",
}

# ── Session state ──────────────────────────────────────────────────────────────
if "messages"        not in st.session_state: st.session_state["messages"]        = [WELCOME]
if "pending_query"   not in st.session_state: st.session_state["pending_query"]   = ""
if "last_submitted"  not in st.session_state: st.session_state["last_submitted"]  = ""
if "input_key"       not in st.session_state: st.session_state["input_key"]       = 0

# ── Process pending query (runs ONCE at top, then cleared) ─────────────────────
pending = st.session_state["pending_query"].strip()
if pending and pending != st.session_state["last_submitted"]:
    st.session_state["last_submitted"] = pending
    st.session_state["messages"].append({
        "role": "user",
        "content": f'<span style="color:#c8d8e8;">{pending}</span>',
        "time": datetime.now().strftime("%H:%M"),
    })
    results  = search_kb(pending, top_k=2)
    response = format_response(results, pending)
    st.session_state["messages"].append({
        "role": "assistant",
        "content": response,
        "time": datetime.now().strftime("%H:%M"),
    })
    st.session_state["pending_query"] = ""
    st.session_state["input_key"]    += 1
    st.rerun()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    sidebar_nav("assistant")

    st.markdown("""
    <div style="font-family:'Share Tech Mono',monospace;font-size:0.65rem;
                color:#1a3a20;letter-spacing:3px;padding:0 4px 8px 4px;">
        QUICK TOPICS
    </div>""", unsafe_allow_html=True)

    quick_topics = [
        "What is FCCU?",
        "Explain distillation",
        "What is a separator?",
        "How does hydrotreating work?",
        "What is HAZOP?",
        "Explain material balance",
        "What is a heat exchanger?",
        "What is catalytic reforming?",
    ]
    for topic in quick_topics:
        if st.button(topic, key=f"qt_{topic}", use_container_width=True):
            if topic != st.session_state["last_submitted"]:
                st.session_state["pending_query"] = topic
                st.session_state["input_key"]    += 1
                st.rerun()

    st.divider()
    if st.button("🗑️  Clear Chat", use_container_width=True):
        st.session_state["messages"]       = [WELCOME]
        st.session_state["pending_query"]  = ""
        st.session_state["last_submitted"] = ""
        st.session_state["input_key"]     += 1
        st.rerun()

# ── Page header ────────────────────────────────────────────────────────────────
st.markdown(
    '<div class="cp-page-title" style="background:linear-gradient(90deg,#66bb6a,#a5d6a7);'
    '-webkit-background-clip:text;-webkit-text-fill-color:transparent;">🤖 AI ASSISTANT</div>',
    unsafe_allow_html=True)
st.markdown(
    '<div style="color:#1a4a20;font-size:0.85rem;margin-bottom:18px;'
    'font-family:Share Tech Mono,monospace;">CHEMICAL ENGINEERING KNOWLEDGE BASE — SEMANTIC SEARCH</div>',
    unsafe_allow_html=True)

# ── Chat display ───────────────────────────────────────────────────────────────
for msg in st.session_state["messages"]:
    if msg["role"] == "user":
        ts = f"YOU · {msg['time']}" if msg["time"] else "YOU"
        st.markdown(
            f'<div class="chat-user">'
            f'<div class="chat-user-meta">{ts}</div>'
            f'{msg["content"]}</div>',
            unsafe_allow_html=True)
    else:
        ts = f"🤖 CHEMPILOT AI · {msg['time']}" if msg["time"] else "🤖 CHEMPILOT AI"
        st.markdown(
            f'<div class="chat-assistant">'
            f'<div class="chat-meta">{ts}</div>'
            f'{msg["content"]}</div>',
            unsafe_allow_html=True)

# ── Input row ──────────────────────────────────────────────────────────────────
st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
col_inp, col_send = st.columns([5, 1])
with col_inp:
    user_input = st.text_input(
        "Ask...",
        placeholder="e.g. What is FCCU? | Explain material balance | How does a separator work?",
        key=f"chat_input_{st.session_state['input_key']}",
        label_visibility="collapsed",
    )
with col_send:
    send_clicked = st.button("ASK →", type="primary", use_container_width=True)

if send_clicked and user_input.strip():
    q = user_input.strip()
    if q != st.session_state["last_submitted"]:
        st.session_state["pending_query"] = q
        st.rerun()

# ── KB Coverage ────────────────────────────────────────────────────────────────
with st.expander("📚 Knowledge Base Coverage", expanded=False):
    st.markdown('<div class="cp-section-title">// AVAILABLE TOPICS</div>', unsafe_allow_html=True)
    ec, pc = st.columns(2)
    with ec:
        st.markdown('<div style="color:#66bb6a;font-family:Orbitron,monospace;font-size:0.72rem;letter-spacing:2px;margin-bottom:7px;">EQUIPMENT</div>', unsafe_allow_html=True)
        for key, info in KB["equipment"].items():
            st.markdown(f'<span class="param-chip">{info["title"]}</span>', unsafe_allow_html=True)
    with pc:
        st.markdown('<div style="color:#66bb6a;font-family:Orbitron,monospace;font-size:0.72rem;letter-spacing:2px;margin-bottom:7px;">PROCESSES &amp; CONCEPTS</div>', unsafe_allow_html=True)
        for key, info in KB["processes"].items():
            st.markdown(f'<span class="param-chip">{info["title"]}</span>', unsafe_allow_html=True)
    total_kw = sum(len(e["keywords"]) for e in KB_ENTRIES)
    st.markdown(f'<div style="margin-top:10px;font-family:Share Tech Mono,monospace;font-size:0.70rem;color:#1a3a20;">ENTRIES: {len(KB_ENTRIES)} · KEYWORDS: {total_kw}</div>', unsafe_allow_html=True)
