"""
pages/Yield_Prediction.py – ChemPilot ML Yield Prediction
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import warnings; warnings.filterwarnings("ignore")

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from utils.styles import inject_base_css, sidebar_nav

st.set_page_config(page_title="ChemPilot – Yield Prediction", page_icon="📈",
                   layout="wide", initial_sidebar_state="expanded")
inject_base_css(accent="#ab47bc")

st.markdown("""
<style>
.pred-bar { background:linear-gradient(135deg,#0a1220,#0d1a2e); border:1px solid #1e3a5f;
    border-radius:10px; padding:16px 18px; margin-bottom:10px; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    sidebar_nav("yield")
    st.divider()
    st.markdown("**Model Settings**")
    n_estimators = st.slider("RF Trees",    50, 300, 150, 50)
    max_depth    = st.slider("Max Depth",    3,  20,  10)
    test_size    = st.slider("Test Split %",10,  40,  20,  5)

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sample_yield_data.csv")
TARGET_META = {
    "gasoline_yield":("Gasoline","#f57c00"),
    "diesel_yield":  ("Diesel",  "#4fc3f7"),
    "lpg_yield":     ("LPG",     "#66bb6a"),
    "residue":       ("Residue", "#ab47bc"),
}

@st.cache_data
def load_data():
    try:
        df_base = pd.read_csv(DATA_PATH)
    except FileNotFoundError:
        df_base = pd.DataFrame()
    np.random.seed(42)
    n = 300
    fr  = np.random.uniform(60, 175, n)
    tmp = np.random.uniform(430, 540, n)
    pr  = np.random.uniform(1.0, 2.5,  n)
    bc  = 0.15*(tmp-430)/110 + 0.10*(1-(fr-60)/115) + 0.05*(pr-1.0)/1.5 + 0.55
    cv  = np.clip(bc + np.random.normal(0, 0.02, n), 0.5, 0.95)
    gas = np.clip(36 + 12*cv + np.random.normal(0,1.2,n), 28, 55)
    die = np.clip(25 -  5*cv + np.random.normal(0,0.9,n), 10, 30)
    lpg = np.clip( 5 +  8*cv + np.random.normal(0,0.7,n),  4, 14)
    res = np.clip(100 - gas - die - lpg + np.random.normal(0,0.5,n), 10, 45)
    df_s = pd.DataFrame({"feed_rate":fr,"temperature":tmp,"pressure":pr,
                          "conversion":cv*100,"gasoline_yield":gas,"diesel_yield":die,
                          "lpg_yield":lpg,"residue":res})
    if not df_base.empty and all(c in df_base.columns for c in ["feed_rate","temperature","pressure"]):
        return pd.concat([df_base, df_s], ignore_index=True).round(3)
    return df_s.round(3)

@st.cache_resource
def train(n_est, max_dep, ts):
    df = load_data()
    feats = ["feed_rate","temperature","pressure"]
    tgts  = [t for t in TARGET_META if t in df.columns]
    X = df[feats].values
    models, metrics, importances = {}, {}, {}
    for t in tgts:
        y = df[t].values
        Xtr,Xte,ytr,yte = train_test_split(X, y, test_size=ts/100, random_state=42)
        rf = RandomForestRegressor(n_estimators=n_est, max_depth=max_dep, random_state=42, n_jobs=-1)
        rf.fit(Xtr, ytr); yp = rf.predict(Xte)
        cv = cross_val_score(rf, X, y, cv=5, scoring="r2")
        models[t]     = rf
        metrics[t]    = {"r2":round(r2_score(yte,yp),4),"mae":round(mean_absolute_error(yte,yp),3),
                         "rmse":round(np.sqrt(mean_squared_error(yte,yp)),3),
                         "cv_mean":round(cv.mean(),4),"cv_std":round(cv.std(),4)}
        importances[t] = dict(zip(feats, rf.feature_importances_))
    return models, metrics, importances, df, feats, tgts

st.markdown('<div class="cp-page-title" style="background:linear-gradient(90deg,#ab47bc,#e040fb);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">📈 YIELD PREDICTION</div>', unsafe_allow_html=True)
st.markdown('<div style="color:#3a1a4a;font-size:0.85rem;margin-bottom:16px;font-family:Share Tech Mono,monospace;">MACHINE LEARNING — RANDOM FOREST REGRESSOR</div>', unsafe_allow_html=True)

with st.spinner("Training RandomForest models..."):
    models, metrics, importances, df, feats, tgts = train(n_estimators, max_depth, test_size)
st.success(f"✅ Models trained on {len(df)} process data points.")

st.markdown('<div class="cp-section-title">// MODEL PERFORMANCE</div>', unsafe_allow_html=True)
for col, t in zip(st.columns(len(tgts)), tgts):
    label, color = TARGET_META[t]; m = metrics[t]
    with col:
        st.markdown(f'<div class="cp-metric-card"><div style="font-family:Orbitron,monospace;font-size:0.72rem;color:{color};letter-spacing:2px;margin-bottom:7px;">{label}</div><div class="cp-metric-num" style="color:{color};">{m["r2"]:.3f}</div><div class="cp-metric-label">R² Score</div><div style="margin-top:7px;font-family:Share Tech Mono,monospace;font-size:0.72rem;color:#2a3a50;">MAE: {m["mae"]} | RMSE: {m["rmse"]}<br>CV: {m["cv_mean"]:.3f} ± {m["cv_std"]:.3f}</div></div>', unsafe_allow_html=True)

st.markdown('<div class="cp-section-title">// PREDICT YIELDS</div>', unsafe_allow_html=True)
pc1, pc2, pc3 = st.columns(3, gap="large")
with pc1: pred_feed = st.number_input("Feed Rate (m³/h)", 50.0, 200.0, 110.0, 5.0)
with pc2: pred_temp = st.number_input("Temperature (°C)", 430.0, 550.0, 490.0, 5.0)
with pc3: pred_pres = st.number_input("Pressure (bar)",    0.8,  3.0,   1.6,  0.1)

cb, _ = st.columns([1,3])
with cb:
    predict = st.button("📈 PREDICT YIELDS", type="primary", use_container_width=True)

BAR_COLORS = ["#f57c00","#4fc3f7","#66bb6a","#ab47bc"]

if predict or "yp_done" in st.session_state:
    if predict:
        st.session_state["yp_done"] = True
        st.session_state["yp_X"]   = [pred_feed, pred_temp, pred_pres]

    Xp = np.array([st.session_state["yp_X"]])
    preds, confs = {}, {}
    for t in tgts:
        p = models[t].predict(Xp)[0]
        s = np.array([tree.predict(Xp)[0] for tree in models[t].estimators_]).std()
        preds[t] = round(p, 2); confs[t] = round(s, 2)

    st.markdown('<div class="cp-section-title">// PREDICTION RESULTS</div>', unsafe_allow_html=True)
    for col, t, color in zip(st.columns(len(tgts)), tgts, BAR_COLORS):
        label = TARGET_META[t][0]; v = preds[t]; c = confs[t]
        with col:
            st.markdown(f'<div class="pred-bar" style="border-color:{color}40;"><div style="font-family:Orbitron,monospace;font-size:0.72rem;color:{color};letter-spacing:2px;margin-bottom:7px;">{label}</div><div style="font-family:Orbitron,monospace;font-size:1.9rem;font-weight:700;color:{color};">{v:.1f}%</div><div style="font-family:Share Tech Mono,monospace;font-size:0.72rem;color:#2a3a50;margin-top:3px;">±{c:.2f}% confidence</div><div style="background:#0a0f1e;border-radius:5px;height:5px;margin-top:9px;"><div style="background:{color};height:100%;width:{min(v,100):.0f}%;border-radius:5px;"></div></div></div>', unsafe_allow_html=True)

    tot = sum(preds.values())
    ok  = "✅ Reasonable" if 90 <= tot <= 110 else "⚠️ Check inputs"
    st.markdown(f'<div style="background:#090e1a;border:1px solid #1a2d40;border-radius:8px;padding:12px 18px;margin-top:8px;text-align:center;font-family:Share Tech Mono,monospace;font-size:0.88rem;color:#4fc3f7;">TOTAL: <b>{tot:.1f}%</b> &nbsp;&nbsp;{ok}</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    tab_fi, tab_bar, tab_sens = st.tabs(["🎯 Feature Importance","📊 Yield Comparison","🔬 Sensitivity"])

    with tab_fi:
        fi_data = []
        for t in tgts:
            lbl = TARGET_META[t][0]
            for feat, imp in importances[t].items():
                fi_data.append({"Target":lbl,"Feature":feat.replace("_"," ").title(),"Importance":round(imp*100,2)})
        fig_fi = px.bar(pd.DataFrame(fi_data), x="Feature", y="Importance", color="Target", barmode="group",
                         color_discrete_map={"Gasoline":"#f57c00","Diesel":"#4fc3f7","LPG":"#66bb6a","Residue":"#ab47bc"})
        fig_fi.update_layout(plot_bgcolor="#070b14",paper_bgcolor="#070b14",font=dict(color="#c8d8e8",family="Exo 2"),
                              xaxis=dict(gridcolor="#0d1f33"),yaxis=dict(gridcolor="#0d1f33",title="Importance (%)"),
                              legend=dict(bgcolor="rgba(0,0,0,0)"),margin=dict(l=20,r=20,t=20,b=20),height=340)
        st.plotly_chart(fig_fi, use_container_width=True)

    with tab_bar:
        fig_b = go.Figure()
        fig_b.add_trace(go.Bar(x=[TARGET_META[t][0] for t in tgts],y=[preds[t] for t in tgts],
                                error_y=dict(type="data",array=[confs[t] for t in tgts],visible=True,color="#4fc3f7"),
                                marker=dict(color=BAR_COLORS,line=dict(color="#070b14",width=1)),
                                text=[f"{preds[t]:.1f}%" for t in tgts],textposition="outside",
                                textfont=dict(family="Orbitron",size=10,color="#c8d8e8")))
        fig_b.update_layout(plot_bgcolor="#070b14",paper_bgcolor="#070b14",font=dict(color="#c8d8e8",family="Exo 2"),
                             xaxis=dict(gridcolor="#0d1f33"),yaxis=dict(gridcolor="#0d1f33",title="Yield (%)"),
                             margin=dict(l=20,r=20,t=30,b=20),height=360)
        st.plotly_chart(fig_b, use_container_width=True)

    with tab_sens:
        T_range = np.linspace(430, 550, 30)
        xv = st.session_state["yp_X"]
        fig_s = go.Figure()
        for t, color in zip(tgts, BAR_COLORS):
            ys = [models[t].predict(np.array([[xv[0], T, xv[2]]]))[0] for T in T_range]
            fig_s.add_trace(go.Scatter(x=T_range, y=ys, name=TARGET_META[t][0],
                                        mode="lines", line=dict(color=color, width=2.5)))
        for t, color in zip(tgts, BAR_COLORS):
            fig_s.add_trace(go.Scatter(x=[xv[1]], y=[preds[t]], mode="markers",
                                        marker=dict(size=10,color=color,symbol="diamond",
                                                    line=dict(color="white",width=1.5)),showlegend=False))
        fig_s.add_vline(x=xv[1], line_dash="dot", line_color="#4fc3f7", opacity=0.4)
        fig_s.update_layout(plot_bgcolor="#070b14",paper_bgcolor="#070b14",font=dict(color="#c8d8e8",family="Exo 2"),
                             xaxis=dict(title="Temperature (°C)",gridcolor="#0d1f33"),
                             yaxis=dict(title="Yield (%)",gridcolor="#0d1f33"),
                             legend=dict(bgcolor="rgba(0,0,0,0)"),margin=dict(l=20,r=20,t=20,b=20),height=360)
        st.plotly_chart(fig_s, use_container_width=True)

else:
    df_v = load_data()
    st.markdown('<div class="cp-section-title">// TRAINING DATA PREVIEW</div>', unsafe_allow_html=True)
    dc1, dc2 = st.columns(2)
    with dc1:
        st.markdown(f'<div style="color:#3a1a4a;font-size:0.83rem;margin-bottom:7px;">Dataset: <b style="color:#ab47bc;">{len(df_v)} process runs</b> · 3 features · 4 targets</div>', unsafe_allow_html=True)
        st.dataframe(df_v.head(10), use_container_width=True, hide_index=True)
    with dc2:
        fig_sc = px.scatter(df_v.sample(min(150,len(df_v))),x="temperature",y="gasoline_yield",
                             color="pressure",color_continuous_scale="plasma",
                             labels={"temperature":"Temperature (°C)","gasoline_yield":"Gasoline Yield (%)"})
        fig_sc.update_layout(plot_bgcolor="#070b14",paper_bgcolor="#070b14",
                              font=dict(color="#c8d8e8",size=11),margin=dict(l=20,r=20,t=20,b=20),height=320)
        st.plotly_chart(fig_sc, use_container_width=True)
    st.markdown('<div style="background:linear-gradient(135deg,#090e1a,#0c1424);border:1px dashed #2a1a3a;border-radius:14px;padding:40px;text-align:center;margin-top:10px;"><div style="font-size:2.5rem;margin-bottom:12px;">📈</div><div style="font-family:Orbitron,monospace;font-size:0.92rem;color:#3a1a4a;letter-spacing:3px;margin-bottom:8px;">SET CONDITIONS &amp; PREDICT</div><div style="color:#1e0e28;font-size:0.86rem;">Enter operating conditions above and click <b style="color:#3a1a4a;">PREDICT YIELDS</b>.</div></div>', unsafe_allow_html=True)
