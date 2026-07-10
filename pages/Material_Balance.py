"""
pages/Material_Balance.py – ChemPilot Material Balance Simulator
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from utils.styles import inject_base_css, sidebar_nav

st.set_page_config(page_title="ChemPilot – Material Balance", page_icon="⚖️",
                   layout="wide", initial_sidebar_state="expanded")
inject_base_css(accent="#26a69a")

st.markdown("""
<style>
.balance-ok  { background:linear-gradient(135deg,#081510,#0a1a12); border:1px solid #26a69a; border-radius:10px; padding:14px 18px; }
.balance-warn{ background:linear-gradient(135deg,#15100a,#1a140a); border:1px solid #f57c00; border-radius:10px; padding:14px 18px; }
.balance-err { background:linear-gradient(135deg,#150808,#1a0a0a); border:1px solid #ef5350; border-radius:10px; padding:14px 18px; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    sidebar_nav("balance")
    st.divider()
    learning_mode = st.toggle("📚 Learning Mode", value=False)
    st.markdown("**Process Type**")
    st.selectbox("Mode", ["Single Reaction","Multi-Product Cracking","Distillation Split","Custom"], label_visibility="collapsed")

st.markdown('<div class="cp-page-title" style="background:linear-gradient(90deg,#26a69a,#80cbc4);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">⚖️ MATERIAL BALANCE</div>', unsafe_allow_html=True)
st.markdown('<div style="color:#1a4a3a;font-size:0.85rem;margin-bottom:16px;font-family:Share Tech Mono,monospace;">STEADY-STATE MASS CONSERVATION CALCULATOR</div>', unsafe_allow_html=True)

if learning_mode:
    with st.expander("📚 Theory & Equations", expanded=True):
        lc1, lc2 = st.columns(2)
        with lc1:
            st.markdown('<div class="cp-section-title">// GOVERNING EQUATION</div>', unsafe_allow_html=True)
            for eq in ["General:  Input + Generation = Output + Consumption + Accumulation",
                       "Steady State (rxn):  In + Gen = Out + Consumption",
                       "No Reaction:  F_in = F_out",
                       "Conversion:  X = (F_A0 - F_A) / F_A0",
                       "Unreacted:   F_unreacted = F_feed × (1 - X)"]:
                st.markdown(f'<code class="cp-formula">{eq}</code>', unsafe_allow_html=True)
        with lc2:
            st.markdown('<div class="cp-section-title">// KEY CONCEPTS</div>', unsafe_allow_html=True)
            for k, v in {"System Boundary":"Imaginary envelope defining the balance",
                         "Basis":"Reference quantity (100 kg feed, 1 hr, etc.)",
                         "Tie Component":"Non-reacting species used as reference",
                         "DOF":"Unknowns − Equations = 0 for solvable system",
                         "Closure":"Sum of outputs / Feed × 100%"}.items():
                st.markdown(f'<div style="margin-bottom:7px;"><span style="color:#26a69a;font-family:Share Tech Mono,monospace;font-size:0.78rem;">{k}: </span><span style="color:#4a8070;font-size:0.85rem;">{v}</span></div>', unsafe_allow_html=True)

st.markdown('<div class="cp-section-title">// PROCESS INPUTS</div>', unsafe_allow_html=True)
ic1, ic2, ic3 = st.columns(3, gap="large")
with ic1:
    feed_flowrate  = st.number_input("Feed Flowrate (kg/h)", 1.0, 1e6, 1000.0, 50.0)
    feed_component = st.text_input("Feed Component", "Hydrocarbon Feed")
with ic2:
    conversion    = st.slider("Overall Conversion (%)", 0.0, 100.0, 75.0, 0.5)
    recycle_ratio = st.number_input("Recycle Ratio", 0.0, 10.0, 0.0, 0.1, help="Recycle/Fresh feed. 0 = no recycle.")
with ic3:
    num_products = st.number_input("Number of Products", 1, 6, 3, 1)
    losses_pct   = st.number_input("Process Losses (%)", 0.0, 10.0, 1.0, 0.1)

st.markdown('<div class="cp-section-title">// PRODUCT STREAMS</div>', unsafe_allow_html=True)
st.markdown('<div style="color:#1a4a3a;font-size:0.83rem;margin-bottom:10px;">Define product names and yield fractions (% of converted feed)</div>', unsafe_allow_html=True)

defaults = [("Gasoline",45.0),("LPG",20.0),("Diesel",25.0),("Fuel Gas",5.0),("Coke",3.0),("Losses",2.0)]
product_defs = []
cols_p = st.columns(min(int(num_products), 3))
for i in range(int(num_products)):
    with cols_p[i % 3]:
        dn = defaults[i][0] if i < len(defaults) else f"Product {i+1}"
        ds = defaults[i][1] if i < len(defaults) else 10.0
        name  = st.text_input(f"Product {i+1} Name",  dn, key=f"pn_{i}")
        split = st.number_input(f"Yield (% converted)", 0.0, 100.0, ds, 0.5, key=f"ps_{i}")
        product_defs.append((name, split))

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
cb, _ = st.columns([1, 3])
with cb:
    calculate = st.button("⚖️ CALCULATE", type="primary", use_container_width=True)

if calculate or "mb_done" in st.session_state:
    if calculate:
        st.session_state["mb_done"] = True
        st.session_state["mb_in"] = {"feed":feed_flowrate,"conv":conversion,"rec":recycle_ratio,
                                      "loss":losses_pct,"prods":product_defs,"fname":feed_component}
    inp = st.session_state["mb_in"]
    F, X, L = inp["feed"], inp["conv"]/100, inp["loss"]/100
    prods = inp["prods"]; fname = inp["fname"]
    converted = F*X; unreacted = F*(1-X); loss_flow = F*L; avail = converted - loss_flow
    total_split = sum(s for _,s in prods)
    results = []
    total_out = 0.0
    for name, sp in prods:
        flow = avail*(sp/total_split) if total_split > 0 else 0.0
        results.append({"Stream":name,"Flowrate (kg/h)":round(flow,2),"% of Feed":round(flow/F*100,2),"Type":"Product"})
        total_out += flow
    results.append({"Stream":f"Unreacted {fname}","Flowrate (kg/h)":round(unreacted,2),"% of Feed":round(unreacted/F*100,2),"Type":"Unreacted"})
    results.append({"Stream":"Process Losses","Flowrate (kg/h)":round(loss_flow,2),"% of Feed":round(loss_flow/F*100,2),"Type":"Losses"})
    total_out += unreacted + loss_flow
    closure = (total_out/F*100) if F > 0 else 0.0

    st.markdown('<div class="cp-section-title">// BALANCE SUMMARY</div>', unsafe_allow_html=True)
    for col, (num, label, color) in zip(st.columns(5), [
        (f"{F:.0f}","Feed (kg/h)","#4fc3f7"),(f"{converted:.1f}","Converted","#26a69a"),
        (f"{unreacted:.1f}","Unreacted","#f57c00"),(f"{loss_flow:.1f}","Losses","#ef5350"),
        (f"{closure:.2f}%","Closure","#ab47bc")]):
        with col:
            st.markdown(f'<div class="cp-metric-card"><div class="cp-metric-num" style="color:{color};">{num}</div><div class="cp-metric-label">{label}</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    dev = abs(closure - 100.0)
    if dev < 1.0:
        st.markdown(f'<div class="balance-ok"><span style="font-family:Orbitron,monospace;font-size:0.80rem;color:#26a69a;letter-spacing:2px;">✅ BALANCE CLOSED</span><br><span style="color:#4a8070;font-size:0.86rem;">Closure: <b>{closure:.3f}%</b> — within ±1% tolerance.</span></div>', unsafe_allow_html=True)
    elif dev < 3.0:
        st.markdown(f'<div class="balance-warn"><span style="font-family:Orbitron,monospace;font-size:0.80rem;color:#f57c00;letter-spacing:2px;">⚠️ MINOR IMBALANCE</span><br><span style="color:#8a6030;font-size:0.86rem;">Closure: <b>{closure:.3f}%</b> — deviation {dev:.2f}%. Check split fractions.</span></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="balance-err"><span style="font-family:Orbitron,monospace;font-size:0.80rem;color:#ef5350;letter-spacing:2px;">❌ NOT CLOSED</span><br><span style="color:#804030;font-size:0.86rem;">Closure: <b>{closure:.3f}%</b> — significant imbalance. Review inputs.</span></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["📊 Results Table","🥧 Pie Chart","🌊 Sankey Diagram"])
    PIE_COLORS = ["#4fc3f7","#26a69a","#ab47bc","#f57c00","#66bb6a","#ef5350","#5c6bc0","#ffd54f"]

    def hex_rgba(h, a=0.5):
        h = h.lstrip("#"); r,g,b = int(h[:2],16),int(h[2:4],16),int(h[4:],16)
        return f"rgba({r},{g},{b},{a})"

    with tab1:
        st.dataframe(pd.DataFrame(results), use_container_width=True, hide_index=True,
                     column_config={"Flowrate (kg/h)":st.column_config.NumberColumn(format="%.2f"),
                                    "% of Feed":st.column_config.ProgressColumn(format="%.1f%%",min_value=0,max_value=100)})
        st.markdown(f'<div style="background:#090e1a;border:1px solid #1a2d40;border-radius:8px;padding:14px 20px;margin-top:10px;text-align:center;font-family:Share Tech Mono,monospace;font-size:0.9rem;">INPUT = <span style="color:#26a69a;">{F:.2f} kg/h</span> &nbsp;|&nbsp; OUTPUT = <span style="color:#ab47bc;">{total_out:.2f} kg/h</span> &nbsp;|&nbsp; ΔMASS = <span style="color:{"#26a69a" if abs(F-total_out)<5 else "#ef5350"};">{abs(F-total_out):.2f} kg/h</span></div>', unsafe_allow_html=True)

    with tab2:
        fig_pie = go.Figure(data=[go.Pie(
            labels=[r["Stream"] for r in results], values=[r["Flowrate (kg/h)"] for r in results],
            hole=0.45, marker=dict(colors=PIE_COLORS[:len(results)], line=dict(color="#070b14",width=2)),
            textfont=dict(family="Exo 2",size=11,color="white"),
            hovertemplate="<b>%{label}</b><br>%{value:.2f} kg/h<br>%{percent}<extra></extra>")])
        fig_pie.add_annotation(text=f"<b>{F:.0f}</b><br>kg/h", x=0.5, y=0.5,
                                font=dict(family="Orbitron",size=12,color="#4fc3f7"), showarrow=False)
        fig_pie.update_layout(plot_bgcolor="#070b14",paper_bgcolor="#070b14",
                               font=dict(color="#c8d8e8"),legend=dict(bgcolor="rgba(0,0,0,0)",font=dict(size=11)),
                               margin=dict(l=20,r=20,t=30,b=20),height=380,
                               title=dict(text="Product Distribution",font=dict(family="Orbitron",size=11,color="#26a69a")))
        st.plotly_chart(fig_pie, use_container_width=True)

    with tab3:
        labels  = [fname] + [r["Stream"] for r in results]
        values  = [r["Flowrate (kg/h)"] for r in results]
        fig_sk  = go.Figure(data=[go.Sankey(
            node=dict(pad=18,thickness=22,label=labels,
                      color=["#4fc3f7"]+PIE_COLORS[:len(results)],
                      line=dict(color="#070b14",width=1)),
            link=dict(source=[0]*len(results),target=list(range(1,len(results)+1)),value=values,
                      color=[hex_rgba(c) for c in PIE_COLORS[:len(results)]],
                      hovertemplate="%{target.label}: <b>%{value:.2f} kg/h</b><extra></extra>"))])
        fig_sk.update_layout(plot_bgcolor="#070b14",paper_bgcolor="#070b14",
                              font=dict(color="#c8d8e8",family="Exo 2"),
                              margin=dict(l=20,r=20,t=40,b=20),height=400,
                              title=dict(text="Material Flow — Sankey",font=dict(family="Orbitron",size=11,color="#26a69a")))
        st.plotly_chart(fig_sk, use_container_width=True)

    if inp["rec"] > 0:
        R = inp["rec"]
        st.markdown('<div class="cp-section-title">// RECYCLE ANALYSIS</div>', unsafe_allow_html=True)
        rec_flow  = unreacted*R/(1+R); purge_flow = unreacted - rec_flow
        st.markdown(f'<div class="cp-card"><div style="font-family:Orbitron,monospace;font-size:0.80rem;color:#4fc3f7;letter-spacing:2px;margin-bottom:12px;">RECYCLE LOOP</div><div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;text-align:center;"><div><div style="font-family:Orbitron,monospace;font-size:1.4rem;color:#f57c00;">{rec_flow:.1f}</div><div style="font-size:0.68rem;color:#3a5a70;font-family:Share Tech Mono,monospace;">RECYCLE (kg/h)</div></div><div><div style="font-family:Orbitron,monospace;font-size:1.4rem;color:#ab47bc;">{purge_flow:.1f}</div><div style="font-size:0.68rem;color:#3a5a70;font-family:Share Tech Mono,monospace;">PURGE (kg/h)</div></div><div><div style="font-family:Orbitron,monospace;font-size:1.4rem;color:#66bb6a;">{R:.2f}</div><div style="font-size:0.68rem;color:#3a5a70;font-family:Share Tech Mono,monospace;">RECYCLE RATIO</div></div></div></div>', unsafe_allow_html=True)
else:
    st.markdown('<div style="background:linear-gradient(135deg,#090e1a,#0c1424);border:1px dashed #1a3030;border-radius:14px;padding:60px 40px;text-align:center;margin-top:16px;"><div style="font-size:2.8rem;margin-bottom:14px;">⚖️</div><div style="font-family:Orbitron,monospace;font-size:0.95rem;color:#1a4a3a;letter-spacing:3px;margin-bottom:8px;">READY TO CALCULATE</div><div style="color:#0e2a20;font-size:0.88rem;">Configure inputs above and click <b style="color:#1a4a3a;">CALCULATE</b>.</div></div>', unsafe_allow_html=True)
