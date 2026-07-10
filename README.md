# ⚗️ ChemPilot — AI-Powered Process Design & Chemical Engineering Assistant

> Process Flow Diagram generation, Material Balance calculations, ML Yield Prediction,
> and an AI Knowledge Assistant — in one platform for chemical engineering students,
> junior engineers, and refinery trainees.

---

## 📁 Project Structure

```
CHEMPILOT/
├── app.py                          # Home / dashboard — clickable module cards
├── pages/
│   ├── Flowsheet_Builder.py        # PFD generation with native Plotly equipment symbols
│   ├── Material_Balance.py         # Mass balance calculator + Sankey diagram
│   ├── Yield_Prediction.py         # RandomForest ML yield prediction
│   └── AI_Assistant.py             # Chat assistant over the knowledge base
├── utils/
│   ├── __init__.py
│   └── styles.py                   # Shared CSS theme + sidebar navigation
├── data/
│   ├── sample_process_data.csv
│   └── sample_yield_data.csv
├── knowledge_base/
│   └── chemical_engineering.json
├── requirements.txt
└── README.md
```

---

## 🚀 Run Instructions

```bash
cd CHEMPILOT
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Opens at `http://localhost:8501`.

---

## 🧭 Navigation

- The **Home page** (`app.py`) is the central dashboard. Each module card is a real
  clickable link that updates the URL query string and triggers `st.switch_page`.
- The **sidebar** (`utils/styles.py → sidebar_nav()`) is the single source of navigation
  on every interior page. Streamlit's auto-generated page list is hidden via
  `[data-testid="stSidebarNav"] { display:none }` to avoid duplicate menus.

---

## 🔷 Flowsheet Builder

Equipment symbols are drawn natively in Plotly (no external image assets) for:

Furnace · Reactor · Separator · Distillation Column · Heat Exchanger ·
Pump · Compressor · Storage Tank · Mixer · Valve

Each symbol uses shape primitives (rectangles, ellipses, paths) styled to resemble
standard PFD conventions — vessels with elliptical heads, tray lines in columns,
tube bundles in heat exchangers, flame cutouts in furnaces, etc. Equipment connects
left-to-right with arrow annotations and stream flow labels.

**Export:** Generate a flowsheet, then click **Export PNG** or **Export PDF** to
download the diagram (requires `kaleido`, included in `requirements.txt`).

---

## ⚖️ Material Balance

Inputs: feed flowrate, conversion %, recycle ratio, process losses, product split
fractions. Outputs: results table, pie chart, Sankey diagram, balance closure %
with traffic-light validation, and recycle loop analysis.

---

## 📈 Yield Prediction

Trains a `RandomForestRegressor` per target (Gasoline, Diesel, LPG, Residue) on
300+ physics-informed synthetic data points blended with the sample CSV. Shows
R²/MAE/RMSE/CV metrics, feature importance, prediction confidence intervals, and
a temperature sensitivity sweep.

---

## 🤖 AI Assistant

Keyword/title-overlap search over a 17-entry curated knowledge base (7 equipment +
10 processes/concepts). Chat history lives only in `st.session_state["messages"]`;
a `pending_query` + `last_submitted` guard prevents duplicate messages on rerun,
and rotating the text-input widget key clears the box after each submission.

---

## 🛠️ Shared Styling

All pages call `inject_base_css(accent="#hex")` from `utils/styles.py` once at
startup. There is exactly one CSS theme source — no per-page duplication, no
wildcard selectors, no cross-page bleed.

---

*ChemPilot — Hackathon Build*
