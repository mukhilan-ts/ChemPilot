"""
pages/Flowsheet_Builder.py – ChemPilot Flowsheet Builder
Real PFD symbols drawn in Plotly via SVG paths.
Export to PNG and PDF via kaleido.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import json, io, base64
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from utils.styles import inject_base_css, sidebar_nav

st.set_page_config(page_title="ChemPilot – Flowsheet Builder", page_icon="🔷",
                   layout="wide", initial_sidebar_state="expanded")
inject_base_css(accent="#4fc3f7")

st.markdown("""
<style>
.equip-card { background:linear-gradient(135deg,#0a1220,#0d1a2e); border:1px solid #1e3a5f;
    border-radius:12px; padding:18px 22px; margin-bottom:12px; }
.param-table { width:100%; border-collapse:collapse; margin-top:8px; }
.param-table th { background:rgba(79,195,247,0.08); color:#4fc3f7;
    font-family:'Share Tech Mono',monospace; font-size:0.75rem;
    padding:6px 10px; text-align:left; letter-spacing:1px; }
.param-table td { color:#7aa4be; font-size:0.83rem; padding:5px 10px;
    border-bottom:1px solid #0e1e2e; }
.rec-card { background:linear-gradient(135deg,#0a1a10,#0d2018); border:1px solid #1e4a30;
    border-left:3px solid #26a69a; border-radius:10px; padding:14px 18px; margin-bottom:10px; }
.safety-box { background:rgba(239,83,80,0.05); border:1px solid #3a1a1a;
    border-left:3px solid #ef5350; border-radius:8px; padding:10px 14px; margin-top:10px; }
.app-chip { background:rgba(79,195,247,0.05); border:1px solid #1a2d40;
    border-radius:5px; padding:2px 9px; font-size:0.80rem; color:#3a6a80;
    display:inline-block; margin:2px; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    sidebar_nav("flowsheet")
    st.divider()
    learning_mode = st.toggle("📚 Learning Mode", value=False)

KB_PATH = os.path.join(os.path.dirname(__file__), "..", "knowledge_base", "chemical_engineering.json")
with open(KB_PATH, "r", encoding="utf-8") as f:
    KB = json.load(f)

# ── Equipment catalogue ───────────────────────────────────────────────────────
EQUIPMENT = {
    "Furnace":             {"color":"#ff6b35","symbol":"🔥","kb_key":"furnace"},
    "Reactor":             {"color":"#4fc3f7","symbol":"⚗️", "kb_key":"reactor"},
    "Separator":           {"color":"#26a69a","symbol":"🫧", "kb_key":"separator"},
    "Distillation Column": {"color":"#ab47bc","symbol":"🏗️","kb_key":"distillation_column"},
    "Heat Exchanger":      {"color":"#f57c00","symbol":"♨️","kb_key":"heat_exchanger"},
    "Pump":                {"color":"#66bb6a","symbol":"🔄", "kb_key":"pump"},
    "Compressor":          {"color":"#5c6bc0","symbol":"💨", "kb_key":"compressor"},
    "Storage Tank":        {"color":"#26c6da","symbol":"🛢️","kb_key":"separator"},
    "Mixer":               {"color":"#ffb300","symbol":"🔀", "kb_key":"reactor"},
    "Valve":               {"color":"#ef5350","symbol":"🔧", "kb_key":"pump"},
}

RECOMMENDATIONS = {
    frozenset(["Furnace","Reactor","Separator"]): {
        "title":"Thermal Cracking / Hydrotreating Configuration",
        "steps":["Furnace preheats feed to reaction temperature (300–550 °C).",
                 "Reactor converts feed over catalyst; monitor temperature profile along bed.",
                 "Separator recovers gas/liquid products and enables unreacted feed recycle."],
        "applications":["Hydrotreating","Thermal Cracking","Catalytic Reforming charge train"],
    },
    frozenset(["Reactor","Separator","Distillation Column"]): {
        "title":"Reaction + Fractionation Train",
        "steps":["Reactor produces mixed products at elevated T and P.",
                 "Separator provides initial gas-liquid split, reducing column load.",
                 "Distillation Column fractionates into on-spec product cuts."],
        "applications":["FCCU downstream","Hydrocracker product recovery","Ethylene plant"],
    },
    frozenset(["Pump","Heat Exchanger","Distillation Column"]): {
        "title":"Classic Distillation Train",
        "steps":["Pump raises feed pressure to column operating pressure.",
                 "Heat Exchanger preheats feed via hot bottoms (feed-bottoms integration).",
                 "Distillation Column separates into overhead and bottoms fractions."],
        "applications":["Crude Atmospheric Distillation","Naphtha Stabiliser","Debutanizer"],
    },
    frozenset(["Compressor","Reactor","Separator"]): {
        "title":"Recycle Gas Compression Loop",
        "steps":["Compressor boosts recycle gas to reactor inlet pressure.",
                 "Reactor operates at elevated H₂ partial pressure for high conversion.",
                 "Separator splits effluent: gas to recycle, liquid to product rundown."],
        "applications":["Hydrotreating","Catalytic Reforming","Hydrocracking"],
    },
}

# ── PFD drawing with Plotly ───────────────────────────────────────────────────
def _eq_shape(fig, eq_name, cx, cy, color, label, idx):
    """Draw a PFD-style symbol for each equipment type using Plotly shapes."""
    w, h = 0.40, 0.26
    x0, x1 = cx - w/2, cx + w/2
    y0, y1 = cy - h/2, cy + h/2

    eq = eq_name.lower()

    if "furnace" in eq:
        # Box with flame cutout
        fig.add_shape(type="rect", x0=x0, y0=y0, x1=x1, y1=y1,
                      fillcolor="#1a0800", line_color=color, line_width=2)
        # Flame path
        fig.add_shape(type="path",
                      path=f"M {cx} {y0+0.04} L {cx-0.06} {y1-0.06} L {cx+0.06} {y1-0.06} Z",
                      fillcolor=color, line_color=color, line_width=1)

    elif "reactor" in eq or "mixer" in eq:
        # Vertical vessel with elliptical heads
        fig.add_shape(type="rect", x0=x0, y0=y0+0.05, x1=x1, y1=y1-0.05,
                      fillcolor="#071828", line_color=color, line_width=2)
        fig.add_shape(type="circle",
                      x0=x0, y0=y1-0.10, x1=x1, y1=y1+0.02,
                      fillcolor="#071828", line_color=color, line_width=2)
        fig.add_shape(type="circle",
                      x0=x0, y0=y0-0.02, x1=x1, y1=y0+0.10,
                      fillcolor="#071828", line_color=color, line_width=2)
        # Internals (tray lines)
        for yline in [y0+0.12, y0+0.18, y0+0.24]:
            if yline < y1 - 0.06:
                fig.add_shape(type="line", x0=x0+0.02, y0=yline, x1=x1-0.02, y1=yline,
                              line=dict(color=color, width=1, dash="dot"))

    elif "separator" in eq or "tank" in eq or "storage" in eq:
        # Horizontal drum
        drum_w = w * 1.15
        drum_h = h * 0.75
        dx0, dx1 = cx - drum_w/2, cx + drum_w/2
        dy0, dy1 = cy - drum_h/2, cy + drum_h/2
        fig.add_shape(type="rect", x0=dx0+0.05, y0=dy0, x1=dx1-0.05, y1=dy1,
                      fillcolor="#071828", line_color=color, line_width=2)
        fig.add_shape(type="circle",
                      x0=dx0-0.02, y0=dy0, x1=dx0+0.08, y1=dy1,
                      fillcolor="#071828", line_color=color, line_width=2)
        fig.add_shape(type="circle",
                      x0=dx1-0.08, y0=dy0, x1=dx1+0.02, y1=dy1,
                      fillcolor="#071828", line_color=color, line_width=2)
        # Liquid level line
        fig.add_shape(type="line", x0=dx0+0.06, y0=cy-0.02, x1=dx1-0.06, y1=cy-0.02,
                      line=dict(color=color, width=1, dash="dash"))

    elif "distillation" in eq or "column" in eq:
        # Tall column with trays
        col_w = w * 0.55
        cx0, cx1 = cx - col_w/2, cx + col_w/2
        fig.add_shape(type="rect", x0=cx0, y0=y0, x1=cx1, y1=y1,
                      fillcolor="#100820", line_color=color, line_width=2)
        for yline in [y0+0.07, y0+0.13, y0+0.19]:
            fig.add_shape(type="line", x0=cx0+0.01, y0=yline, x1=cx1-0.01, y1=yline,
                          line=dict(color=color, width=1))
        # Feed nozzle
        fig.add_shape(type="line", x0=cx1, y0=cy, x1=cx1+0.06, y1=cy,
                      line=dict(color=color, width=2))

    elif "heat" in eq or "exchanger" in eq:
        # Shell & tube symbol: rectangle + circle overlay
        fig.add_shape(type="rect", x0=x0, y0=y0+0.04, x1=x1, y1=y1-0.04,
                      fillcolor="#0a0f1a", line_color=color, line_width=2)
        # Tube bundle lines
        for xi in [x0+0.08, x0+0.14, x0+0.20, x0+0.26]:
            if xi < x1 - 0.05:
                fig.add_shape(type="line", x0=xi, y0=y0+0.05, x1=xi, y1=y1-0.05,
                              line=dict(color=color, width=1, dash="dot"))
        # Shell nozzles
        fig.add_shape(type="line", x0=cx, y0=y0+0.04, x1=cx, y1=y0-0.04,
                      line=dict(color=color, width=2))
        fig.add_shape(type="line", x0=cx, y0=y1-0.04, x1=cx, y1=y1+0.04,
                      line=dict(color=color, width=2))

    elif "pump" in eq or "valve" in eq:
        # Circle (impeller casing)
        r = 0.13
        fig.add_shape(type="circle",
                      x0=cx-r, y0=cy-r, x1=cx+r, y1=cy+r,
                      fillcolor="#081808", line_color=color, line_width=2)
        # Arrow inside
        fig.add_annotation(x=cx, y=cy, text="▶", showarrow=False,
                           font=dict(size=10, color=color), xref="x", yref="y")

    elif "compressor" in eq:
        # Triangle pointing right (compressor symbol)
        fig.add_shape(type="path",
                      path=f"M {x0} {y0} L {x0} {y1} L {x1} {cy} Z",
                      fillcolor="#080818", line_color=color, line_width=2)

    else:
        # Generic box
        fig.add_shape(type="rect", x0=x0, y0=y0, x1=x1, y1=y1,
                      fillcolor="#0a1220", line_color=color, line_width=2)

    # Equipment label below symbol
    short = label.replace("Distillation Column","Dist. Column").replace("Heat Exchanger","Heat Exch.")
    fig.add_annotation(x=cx, y=y0-0.06, text=f"<b>{short}</b>",
                       showarrow=False, font=dict(family="Exo 2", size=10, color=color),
                       xref="x", yref="y", align="center")
    # Tag badge
    fig.add_annotation(x=cx+w/2-0.01, y=y1+0.02,
                       text=f"<b>E-{idx:02d}</b>", showarrow=False,
                       font=dict(family="Share Tech Mono", size=8, color="#1e3a5f"),
                       xref="x", yref="y", bgcolor="#070b14",
                       bordercolor=color, borderwidth=1, borderpad=2)


def draw_pfd(eq_list, feed_flow):
    n = len(eq_list)
    total = n + 2
    spacing = 1.0
    xs = [i * spacing for i in range(total)]
    cy = 0.55

    fig = go.Figure()
    fig.update_layout(
        xaxis=dict(visible=False, range=[-0.55, xs[-1]+0.55]),
        yaxis=dict(visible=False, range=[0.05, 1.05]),
        plot_bgcolor="#070b14", paper_bgcolor="#070b14",
        margin=dict(l=10, r=10, t=36, b=10),
        height=340, showlegend=False,
    )

    # Background grid dots
    for xi in xs:
        fig.add_shape(type="line", x0=xi, y0=0.08, x1=xi, y1=1.0,
                      line=dict(color="#0a1220", width=1, dash="dot"))

    # Process title
    fig.add_annotation(x=(xs[0]+xs[-1])/2, y=0.97,
                       text="<b>PROCESS FLOW DIAGRAM — ChemPilot PFD</b>",
                       showarrow=False, font=dict(family="Orbitron", size=12, color="#2a5070"),
                       xref="x", yref="y")

    # FEED node
    fig.add_shape(type="rect", x0=xs[0]-0.28, y0=cy-0.14, x1=xs[0]+0.28, y1=cy+0.14,
                  fillcolor="#0a1f30", line_color="#4fc3f7", line_width=2, line_dash="dot")
    fig.add_annotation(x=xs[0], y=cy,
                       text=f"<b>FEED</b><br><span style='font-size:9px'>{feed_flow} kg/h</span>",
                       showarrow=False, font=dict(family="Orbitron", size=10, color="#4fc3f7"),
                       xref="x", yref="y", align="center")

    # Equipment nodes
    for i, eq in enumerate(eq_list):
        color = EQUIPMENT[eq]["color"]
        _eq_shape(fig, eq, xs[i+1], cy, color, eq, i+1)

    # PRODUCT node
    fig.add_shape(type="rect", x0=xs[-1]-0.28, y0=cy-0.14, x1=xs[-1]+0.28, y1=cy+0.14,
                  fillcolor="#0a2018", line_color="#26a69a", line_width=2, line_dash="dot")
    fig.add_annotation(x=xs[-1], y=cy, text="<b>PRODUCT</b>",
                       showarrow=False, font=dict(family="Orbitron", size=10, color="#26a69a"),
                       xref="x", yref="y")

    # Stream arrows + flow labels
    for i in range(total - 1):
        x_start = xs[i] + (0.28 if i == 0 else 0.22)
        x_end   = xs[i+1] - (0.28 if i == n else 0.22)
        flow    = feed_flow if i == 0 else round(feed_flow * (1 - 0.07*i), 1)
        mid_x   = (x_start + x_end) / 2

        fig.add_annotation(x=x_end, y=cy, ax=x_start, ay=cy,
                           xref="x", yref="y", axref="x", ayref="y",
                           showarrow=True, arrowhead=3, arrowsize=1.2,
                           arrowwidth=2, arrowcolor="#2a5070")
        fig.add_annotation(x=mid_x, y=cy+0.16,
                           text=f"<b style='color:#4fc3f7'>{flow} kg/h</b>",
                           showarrow=False, font=dict(family="Share Tech Mono", size=9, color="#2a5070"),
                           xref="x", yref="y")
        # Stream tag
        fig.add_annotation(x=mid_x, y=cy-0.20,
                           text=f"S-{i+1:02d}",
                           showarrow=False, font=dict(family="Share Tech Mono", size=8, color="#1a3a50"),
                           xref="x", yref="y")
    return fig


# ── Page layout ───────────────────────────────────────────────────────────────
st.markdown('<div class="cp-page-title" style="background:linear-gradient(90deg,#4fc3f7,#00e5ff);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">🔷 FLOWSHEET BUILDER</div>', unsafe_allow_html=True)
st.markdown('<div style="color:#2a5070;font-size:0.85rem;margin-bottom:18px;font-family:Share Tech Mono,monospace;">PROCESS FLOW DIAGRAM GENERATOR — ENGINEERING PFD SYMBOLS</div>', unsafe_allow_html=True)

col_inp, col_seq = st.columns([1, 2], gap="large")
with col_inp:
    st.markdown('<div class="cp-section-title">// FEED CONDITIONS</div>', unsafe_allow_html=True)
    feed_flowrate = st.number_input("Feed Flowrate (kg/h)", 1.0, 100000.0, 1000.0, 100.0)

    st.markdown('<div class="cp-section-title">// UNIT OPERATIONS</div>', unsafe_allow_html=True)
    selected_equipment = st.multiselect(
        "Select Equipment (in process order)",
        options=list(EQUIPMENT.keys()),
        default=["Furnace", "Reactor", "Separator"],
    )

with col_seq:
    st.markdown('<div class="cp-section-title">// SEQUENCE PREVIEW</div>', unsafe_allow_html=True)
    if selected_equipment:
        seq = '<div style="display:flex;align-items:center;flex-wrap:wrap;gap:6px;padding:10px 0;">'
        seq += '<span style="background:#0a1f30;border:1px solid #4fc3f740;border-radius:6px;padding:5px 12px;font-family:Share Tech Mono,monospace;font-size:0.75rem;color:#4fc3f7;">FEED</span>'
        for eq in selected_equipment:
            c = EQUIPMENT[eq]["color"]; s = EQUIPMENT[eq]["symbol"]
            seq += f'<span style="color:{c};padding:0 3px;font-size:0.9rem;">→</span>'
            seq += f'<span style="background:#0a1220;border:1px solid {c}50;border-radius:6px;padding:5px 12px;font-size:0.78rem;color:{c};">{s} {eq}</span>'
        seq += '<span style="color:#26a69a;padding:0 3px;font-size:0.9rem;">→</span>'
        seq += '<span style="background:#0a2018;border:1px solid #26a69a40;border-radius:6px;padding:5px 12px;font-family:Share Tech Mono,monospace;font-size:0.75rem;color:#26a69a;">PRODUCT</span>'
        seq += '</div>'
        st.markdown(seq, unsafe_allow_html=True)
    else:
        st.markdown('<div style="color:#1e3a50;font-size:0.85rem;padding:20px 0;">Select equipment above to preview the sequence.</div>', unsafe_allow_html=True)

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
cb1, cb2, cb3, _ = st.columns([1, 1, 1, 2])
with cb1:
    generate = st.button("🔷 GENERATE PFD", type="primary", use_container_width=True)
with cb2:
    export_png = st.button("📷 EXPORT PNG", use_container_width=True)
with cb3:
    export_pdf = st.button("📄 EXPORT PDF", use_container_width=True)

if generate or "pfd_generated" in st.session_state:
    if generate:
        if not selected_equipment:
            st.error("⚠️ Select at least one piece of equipment.")
            st.stop()
        st.session_state["pfd_generated"] = True
        st.session_state["pfd_eq"]   = selected_equipment
        st.session_state["pfd_feed"] = feed_flowrate

    eq_list  = st.session_state.get("pfd_eq", selected_equipment)
    feed_val = st.session_state.get("pfd_feed", feed_flowrate)

    st.markdown('<div class="cp-section-title">// PROCESS FLOW DIAGRAM</div>', unsafe_allow_html=True)
    fig = draw_pfd(eq_list, feed_val)

    # Export PNG
    if export_png:
        try:
            img_bytes = fig.to_image(format="png", width=1600, height=600, scale=2)
            st.download_button(
                label="⬇️ Download PFD.png",
                data=img_bytes,
                file_name="ChemPilot_PFD.png",
                mime="image/png",
                key="dl_png",
            )
        except Exception:
            st.warning("PNG export requires the `kaleido` package: `pip install kaleido`")

    # Export PDF
    if export_pdf:
        try:
            pdf_bytes = fig.to_image(format="pdf", width=1600, height=600, scale=2)
            st.download_button(
                label="⬇️ Download PFD.pdf",
                data=pdf_bytes,
                file_name="ChemPilot_PFD.pdf",
                mime="application/pdf",
                key="dl_pdf",
            )
        except Exception:
            st.warning("PDF export requires the `kaleido` package: `pip install kaleido`")

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": True,
                    "toImageButtonOptions": {"format":"png","filename":"ChemPilot_PFD","scale":2}})

    # Stream table
    n_eq = len(eq_list)
    rows = []
    for i in range(n_eq + 1):
        if i == 0:
            frm, to, flow = "FEED", eq_list[0], feed_val
        elif i < n_eq:
            frm, to = eq_list[i-1], eq_list[i]
            flow = round(feed_val*(1-0.07*i), 1)
        else:
            frm, to = eq_list[-1], "PRODUCT"
            flow = round(feed_val*(1-0.07*n_eq), 1)
        rows.append({"Stream":f"S-{i+1:02d}","From":frm,"To":to,"Flowrate (kg/h)":flow,"Phase":"Mixed"})

    st.markdown('<div class="cp-section-title">// STREAM SUMMARY</div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True,
                 column_config={"Flowrate (kg/h)":st.column_config.NumberColumn(format="%.1f")})

    # Equipment info
    st.markdown('<div class="cp-section-title">// EQUIPMENT INFORMATION</div>', unsafe_allow_html=True)
    for eq in eq_list:
        kb_key = EQUIPMENT[eq]["kb_key"]
        info   = KB["equipment"].get(kb_key, {})
        color  = EQUIPMENT[eq]["color"]
        sym    = EQUIPMENT[eq]["symbol"]
        with st.expander(f"{sym}  {eq}", expanded=False):
            c1, c2 = st.columns(2, gap="large")
            with c1:
                st.markdown(f'<div style="color:{color};font-family:Orbitron,monospace;font-size:0.78rem;letter-spacing:2px;margin-bottom:7px;">PURPOSE</div>', unsafe_allow_html=True)
                st.markdown(f'<div style="color:#6a94b0;font-size:0.88rem;line-height:1.65;">{info.get("definition","N/A")}</div>', unsafe_allow_html=True)
                st.markdown(f'<div style="color:{color};font-family:Orbitron,monospace;font-size:0.78rem;letter-spacing:2px;margin:12px 0 7px 0;">APPLICATIONS</div>', unsafe_allow_html=True)
                for app in info.get("industrial_applications", []):
                    st.markdown(f'<span class="app-chip">▸ {app}</span>', unsafe_allow_html=True)
            with c2:
                st.markdown(f'<div style="color:{color};font-family:Orbitron,monospace;font-size:0.78rem;letter-spacing:2px;margin-bottom:7px;">KEY PARAMETERS</div>', unsafe_allow_html=True)
                params = info.get("key_parameters", {})
                rows_html = "<table class='param-table'><tr><th>PARAMETER</th><th>DESCRIPTION</th></tr>"
                for p, d in list(params.items())[:5]:
                    rows_html += f"<tr><td><b>{p}</b></td><td>{d}</td></tr>"
                rows_html += "</table>"
                st.markdown(rows_html, unsafe_allow_html=True)
            if learning_mode:
                st.markdown(f'<div style="color:{color};font-family:Orbitron,monospace;font-size:0.78rem;letter-spacing:2px;margin:12px 0 7px 0;">📚 EQUATIONS</div>', unsafe_allow_html=True)
                for lbl, formula in info.get("design_equations", {}).items():
                    st.markdown(f'<code class="cp-formula">{lbl}: {formula}</code>', unsafe_allow_html=True)
            if info.get("safety_considerations"):
                st.markdown(f'<div class="safety-box"><span style="font-family:Orbitron,monospace;font-size:0.72rem;color:#e57373;letter-spacing:1px;">⚠️ SAFETY</span><br><span style="color:#8ab4cc;font-size:0.84rem;">{info["safety_considerations"]}</span></div>', unsafe_allow_html=True)

    # Recommendations
    st.markdown('<div class="cp-section-title">// DESIGN RECOMMENDATIONS</div>', unsafe_allow_html=True)
    eq_set = frozenset(eq_list)
    matched = False
    for ks, rec in RECOMMENDATIONS.items():
        if ks.issubset(eq_set) and len(ks) >= 2:
            matched = True
            steps_html = "".join(f"<li>{s}</li>" for s in rec["steps"])
            apps_html  = "".join(f'<span style="background:rgba(38,166,154,0.08);border:1px solid #1a3a30;border-radius:5px;padding:2px 9px;font-size:0.76rem;color:#3a8070;margin-right:5px;">{a}</span>' for a in rec["applications"])
            st.markdown(f'<div class="rec-card"><div style="font-family:Orbitron,monospace;font-size:0.76rem;color:#4fc3f7;letter-spacing:2px;margin-bottom:9px;">✅ {rec["title"]}</div><ol style="color:#4a8a70;font-size:0.86rem;line-height:1.8;padding-left:16px;">{steps_html}</ol><div style="margin-top:8px;">{apps_html}</div></div>', unsafe_allow_html=True)
    if not matched:
        st.markdown('<div class="rec-card"><p style="color:#4a8a70;font-size:0.86rem;margin:0;">💡 Custom configuration. Ensure logical sequence: heating/compression → reaction → separation. Add heat integration (Heat Exchanger) to reduce furnace duty by 15–30%.</p></div>', unsafe_allow_html=True)
    if "Furnace" in eq_list and "Heat Exchanger" not in eq_list:
        st.info("💡 **Energy Tip:** A Heat Exchanger before the Furnace can recover 15–30% of fired duty using hot product streams.")
else:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#090e1a,#0c1424);border:1px dashed #1a2d40;
                border-radius:14px;padding:60px 40px;text-align:center;margin-top:16px;">
        <div style="font-size:2.8rem;margin-bottom:14px;">🔷</div>
        <div style="font-family:Orbitron,monospace;font-size:0.95rem;color:#2a5070;letter-spacing:3px;margin-bottom:8px;">READY TO GENERATE</div>
        <div style="color:#1e3a50;font-size:0.88rem;">Select unit operations and click <b style="color:#2a5070;">GENERATE PFD</b>.</div>
    </div>""", unsafe_allow_html=True)
