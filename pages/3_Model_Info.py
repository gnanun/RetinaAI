import textwrap
import streamlit as st

from config import METRICS_PATH, MODEL_PATH
from utils.model_artifacts import load_evaluation_metrics, load_model_metadata
from utils.navigation import render_top_navigation


st.set_page_config(
    page_title="RetinaAI | Model Information",
    page_icon=":material/psychology:",
    layout="wide",
    initial_sidebar_state="collapsed"
)
# ─────────────────────────────────────────────────────────────
# SHARED LIGHT GLASS UI
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&display=swap');

:root {
  --surface: rgba(255,255,255,0.78);
  --surface-solid: #ffffff;
  --border: rgba(15,23,42,0.08);
  --text: #0f172a;
  --text-muted: #64748b;
  --accent: #0ea5e9;
  --accent-soft: rgba(14,165,233,0.10);
  --accent2: #14b8a6;
  --radius-lg: 20px;
  --shadow: 0 8px 30px rgba(15,23,42,0.06);
  --shadow-hover: 0 14px 40px rgba(14,165,233,0.12);
}

.stApp {
  background:
    radial-gradient(1200px 600px at 10% -10%, rgba(14,165,233,0.08), transparent 60%),
    radial-gradient(900px 500px at 90% 0%, rgba(20,184,166,0.07), transparent 55%),
    #f6f9fc !important;
  color: var(--text) !important;
  font-family: 'Inter', sans-serif;
}
.stApp * { color: var(--text); }
.block-container {
  padding-top: 1rem !important;
  padding-bottom: 2rem !important;
  width: 100% !important;
  max-width: none !important;
}
section[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"] {
  display: none !important;
}
header[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stToolbar"] { display: none !important; }

/* SIDEBAR */
[data-testid="stSidebar"] {
  background: rgba(255,255,255,0.92) !important;
  backdrop-filter: blur(18px);
  border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * { color: var(--text) !important; }
[data-testid="stSidebar"] a {
  color: var(--text) !important;
  border-radius: 10px;
  transition: all 0.18s ease;
  font-weight: 500;
  padding: 0.4rem 0.6rem;
}
[data-testid="stSidebar"] a:hover,
[data-testid="stSidebar"] a[aria-current="page"] {
  background: var(--accent-soft) !important;
  color: var(--accent) !important;
  border-left: 3px solid var(--accent);
}
.sb-brand { display:flex; align-items:center; gap:10px; font-size:1.4rem; font-weight:700; letter-spacing:-0.02em; }
.sb-brand svg { color: var(--accent); }
.sb-sub { font-size:0.78rem; color: var(--text-muted); font-weight:400; padding-left: 34px; }

/* TOP HEADER */
.topbar {
  display:flex; align-items:center; justify-content:space-between;
  background: var(--surface);
  backdrop-filter: blur(16px);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 0.8rem 1.4rem;
  margin-bottom: 0.8rem;
  box-shadow: var(--shadow);
}
.topbar-left { display:flex; align-items:center; gap:0.7rem; font-weight:700; font-size:1.1rem; }
.topbar-left .badge {
  font-size:0.62rem; font-weight:700; letter-spacing:0.8px;
  background: var(--accent-soft); color: var(--accent);
  padding:0.25rem 0.7rem; border-radius:999px; text-transform:uppercase;
  border:1px solid rgba(14,165,233,0.2);
}
.topbar-right { display:flex; align-items:center; gap:1rem; font-size:0.82rem; color: var(--text-muted); font-weight:500; }
.topbar-right .chip {
  display:flex; align-items:center; gap:0.45rem;
  background: rgba(15,23,42,0.04);
  border: 1px solid var(--border);
  padding:0.35rem 0.8rem; border-radius:999px;
}
.status-dot {
  width:7px; height:7px; border-radius:50%;
  background:#10b981; box-shadow:0 0 0 3px rgba(16,185,129,0.18);
  display:inline-block; animation: pulseDot 2.2s infinite;
}
@keyframes pulseDot { 0%,100%{opacity:1;} 50%{opacity:0.45;} }

/* TOP NAVBAR */
.topnav {
  display:flex; align-items:center; gap:0.4rem;
  background: var(--surface);
  backdrop-filter: blur(16px);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 0.4rem 0.6rem;
  margin-bottom: 1.4rem;
  box-shadow: var(--shadow);
  flex-wrap: wrap;
}
.topnav a {
  display:inline-flex; align-items:center; gap:0.45rem;
  padding: 0.55rem 1rem;
  border-radius: 12px;
  font-size: 0.86rem;
  font-weight: 600;
  color: var(--text-muted) !important;
  text-decoration: none !important;
  transition: all 0.18s ease;
}
.topnav a:hover { background: var(--accent-soft); color: var(--accent) !important; }
.topnav a.active {
  background: var(--accent);
  color: #ffffff !important;
  box-shadow: 0 4px 12px rgba(14,165,233,0.3);
}
.topnav a svg { width:16px; height:16px; }

/* PAGE TITLE */
.page-title {
  font-size: 1.9rem; font-weight: 700; letter-spacing: -0.03em;
  display:flex; align-items:center; gap:0.6rem; margin-bottom: 0.2rem;
}
.page-sub { font-size: 0.95rem; color: var(--text-muted); margin-bottom: 1.4rem; }

/* CARDS */
.card {
  background: var(--surface);
  backdrop-filter: blur(12px);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1.5rem;
  box-shadow: var(--shadow);
  margin-bottom: 1.2rem;
}
.card h3 {
  font-size: 1.05rem; font-weight: 600; margin-bottom: 0.9rem;
  display:flex; align-items:center; gap:0.55rem;
}
.card h3 svg { color: var(--accent); }
.card p { font-size: 0.92rem; color: var(--text-muted); line-height: 1.6; margin: 0; }

/* METRIC CARDS */
.metric-card {
  background: var(--surface);
  backdrop-filter: blur(12px);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1.5rem 1.3rem;
  box-shadow: var(--shadow);
  transition: all 0.22s ease;
  height: 100%;
}
.metric-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-hover);
  border-color: rgba(14,165,233,0.28);
}
.metric-top { display:flex; align-items:center; justify-content:space-between; margin-bottom: 0.9rem; }
.metric-icon {
  width: 38px; height: 38px; border-radius: 12px;
  background: var(--accent-soft);
  display:flex; align-items:center; justify-content:center;
  color: var(--accent);
}
.metric-label {
  font-size: 0.72rem; text-transform: uppercase;
  letter-spacing: 0.9px; color: var(--text-muted); font-weight: 600;
}
.metric-value {
  font-size: 1.8rem; font-weight: 700; color: var(--text);
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
}

/* CONFIG LIST */
.config-row {
  display:flex; align-items:center; justify-content:space-between;
  padding: 0.65rem 0;
  border-bottom: 1px solid var(--border);
  font-size: 0.9rem;
}
.config-row:last-child { border-bottom: none; }
.config-key { color: var(--text-muted); font-weight: 500; }
.config-val { color: var(--text); font-weight: 600; font-variant-numeric: tabular-nums; }

/* EVAL GRID */
.eval-grid {
  display:grid; grid-template-columns: repeat(3, 1fr); gap: 0.9rem;
}
.eval-item {
  background: rgba(14,165,233,0.05);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 1rem 1.1rem;
  transition: all 0.2s ease;
}
.eval-item:hover {
  border-color: rgba(14,165,233,0.35);
  background: rgba(14,165,233,0.09);
  transform: translateY(-2px);
}
.eval-name { font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.8px; color: var(--text-muted); font-weight: 600; margin-bottom: 0.35rem; }
.eval-val { font-size: 1.4rem; font-weight: 700; color: var(--text); font-variant-numeric: tabular-nums; }

/* FOOTER */
.footer-wrap {
  margin-top: 2.4rem; background: var(--surface); backdrop-filter: blur(16px);
  border: 1px solid var(--border); border-radius: 24px;
  padding: 1.6rem 2rem; box-shadow: var(--shadow);
}
.footer-grid {
  display:grid; grid-template-columns: 1.6fr 1fr 1fr 1fr;
  gap: 1.6rem; padding-bottom: 1.2rem; border-bottom: 1px solid var(--border);
}
.footer-brand { display:flex; align-items:center; gap:0.6rem; font-weight: 700; font-size: 1.05rem; }
.footer-brand svg { color: var(--accent); }
.footer-desc { font-size: 0.82rem; color: var(--text-muted); line-height: 1.55; max-width: 280px; }
.footer-col h4 { font-size: 0.72rem; text-transform: uppercase; color: var(--text-muted); margin-bottom: 0.7rem; }
.footer-col a { display:block; font-size: 0.84rem; color: var(--text); text-decoration: none; padding: 0.25rem 0; }
.footer-col a:hover { color: var(--accent); }
.footer-bottom { display:flex; justify-content:space-between; padding-top: 1rem; font-size: 0.78rem; color: var(--text-muted); }

@media (max-width: 700px) {
  .eval-grid { grid-template-columns: 1fr 1fr; }
  .footer-grid { grid-template-columns: 1fr 1fr; }
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# ICONS
# ─────────────────────────────────────────────────────────────
ICONS = {
    "eye": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/><circle cx="12" cy="12" r="3"/></svg>',
    "layers": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/></svg>',
    "cpu": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/></svg>',
    "home": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>',
    "microscope": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 1 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2Z"/><path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/></svg>',
    "bar_chart": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" x2="12" y1="20" y2="10"/><line x1="18" x2="18" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="16"/></svg>',
    "brain": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z"/><path d="M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z"/><path d="M15 13a4.5 4.5 0 0 1-3-4 4.5 4.5 0 0 1-3 4"/></svg>',
    "info": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>',
    "history": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l4 2"/></svg>',
    "sliders": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="4" x2="4" y1="21" y2="14"/><line x1="4" x2="4" y1="10" y2="3"/><line x1="12" x2="12" y1="21" y2="12"/><line x1="12" x2="12" y1="8" y2="3"/><line x1="20" x2="20" y1="21" y2="16"/><line x1="20" x2="20" y1="12" y2="3"/><line x1="2" x2="6" y1="14" y2="14"/><line x1="10" x2="14" y1="8" y2="8"/><line x1="18" x2="22" y1="16" y2="16"/></svg>',
    "target": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>',
    "activity": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>',
}

def icon(name, size=20):
    svg = ICONS.get(name, "")
    return svg.replace('width="20"', f'width="{size}"').replace('height="20"', f'height="{size}"')

def html(s):
    st.markdown(textwrap.dedent(s).strip(), unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# HEADER + TOP NAVBAR
# ─────────────────────────────────────────────────────────────
html(f"""
<div class="topbar">
  <div class="topbar-left">{icon("eye", 22)} RetinaAI <span class="badge">Model Info</span></div>
  <div class="topbar-right">
    <span class="chip"><span class="status-dot"></span>Classifier artifact</span>
    <span class="chip">{icon("cpu", 15)} EfficientNetB0</span>
    <span class="chip">{icon("layers", 15)} 5 grades</span>
  </div>
</div>
""")

render_top_navigation("Model Information")

# ─────────────────────────────────────────────────────────────
# PAGE CONTENT
# ─────────────────────────────────────────────────────────────
html(f'<div class="page-title">{icon("brain", 28)} Model Information</div>')
html('<div class="page-sub">EfficientNetB0 architecture and training configuration.</div>')

# Architecture card
html(f"""
<div class="card">
  <h3>{icon("cpu", 18)} EfficientNetB0 Architecture</h3>
  <p>The stored classifier uses an EfficientNetB0 backbone followed by global average pooling, dropout and a five-class softmax layer. The checkpoint confirms the architecture; its training-data provenance and pretrained-weight source are not recorded.</p>
</div>
""")

# Two metric cards
c1, c2 = st.columns(2)
with c1:
    html(f"""
    <div class="metric-card">
      <div class="metric-top"><div class="metric-icon">{icon("layers", 19)}</div></div>
      <div class="metric-label">Input Image Size</div>
      <div class="metric-value">224 × 224</div>
    </div>
    """)
with c2:
    html(f"""
    <div class="metric-card">
      <div class="metric-top"><div class="metric-icon">{icon("layers", 19)}</div></div>
      <div class="metric-label">Output Classes</div>
      <div class="metric-value">5</div>
    </div>
    """)

# Training config
metadata = load_model_metadata()
st.write("**Model artifact:**", MODEL_PATH.name)
st.write("**Model version:**", metadata.get("version", "not recorded") if metadata else "not recorded")
st.write("**Training date:**", metadata.get("training_date", "not recorded") if metadata else "not recorded")
if metadata:
    st.write("**Training dataset:**", metadata.get("dataset", "not recorded"))
    st.write("**Evaluation split:**", metadata.get("evaluation_split", "not recorded"))
    st.write("**Evaluation date:**", metadata.get("evaluated_at", "not recorded"))
    st.write(
        "**Calibration temperature:**",
        metadata.get("calibration_temperature", "not calibrated"),
    )
    st.write("**Split sizes:**", metadata.get("split_sizes", "not recorded"))
    st.write("**Preprocessing:**", metadata.get("preprocessing", "not recorded"))

training_config = metadata.get("training_config") if metadata else None
if training_config:
    html(f'<div class="card" style="margin-top:1.2rem;"><h3>{icon("sliders", 18)} Training Configuration</h3>')
    for name, value in training_config.items():
        st.write(f"**{name.replace('_', ' ').title()}:** {value}")
    st.markdown("</div>", unsafe_allow_html=True)
else:
    st.info("Training configuration metadata is not available for this model artifact.")

metrics = load_evaluation_metrics()
if metrics:
    metric_labels = {
        "accuracy": "Recorded accuracy",
        "balanced_accuracy": "Balanced accuracy",
        "precision_macro": "Macro precision",
        "recall_macro": "Macro recall",
        "sensitivity_macro": "Macro sensitivity",
        "specificity_macro": "Macro specificity",
        "f1_macro": "Macro F1-score",
        "f1_weighted": "Weighted F1-score",
        "quadratic_weighted_kappa": "Quadratic weighted kappa",
        "test_loss": "Recorded test loss",
    }
    displayed = False
    html(f'<div class="card"><h3>{icon("target", 18)} Evaluation Results</h3>')
    for key, label in metric_labels.items():
        value = metrics.get(key)
        if not isinstance(value, (int, float)):
            continue
        displayed = True
        formatted = (
            f"{float(value) * 100:.2f}%"
            if key
            in {
                "accuracy",
                "balanced_accuracy",
                "precision_macro",
                "recall_macro",
                "sensitivity_macro",
                "specificity_macro",
                "f1_macro",
                "f1_weighted",
            }
            and 0 <= float(value) <= 1
            else f"{float(value):.4f}"
        )
        st.write(f"**{label}:** {formatted}")
    if metadata:
        st.write("**Evaluation split:**", metadata.get("evaluation_split", "not recorded"))
        st.write("**Dataset:**", metadata.get("dataset", "not recorded"))
    else:
        st.warning(
            f"Metrics loaded from {METRICS_PATH.name}; dataset and evaluation-split "
            "provenance are not recorded in the available artifact."
        )
    if not displayed:
        st.info("The metrics artifact contains no supported evaluation values.")
    st.markdown("</div>", unsafe_allow_html=True)
else:
    st.info(f"No evaluation metrics are available at {METRICS_PATH}.")

st.warning(
    "The fundus-image detector is configured with a three-CNN equal-weight ensemble. "
    "Retinal structure and lesion inference remain unavailable; the packaged weights "
    "do not establish clinical validation."
)

# ─────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────
html(f"""
<div class="footer-wrap">
  <div class="footer-grid">
    <div>
      <div class="footer-brand">{icon("eye", 20)} RetinaAI</div>
      <div class="footer-desc">AI-Based Diabetic Retinopathy Detection. Analyze retinal fundus images with a deep learning model built on EfficientNetB0.</div>
    </div>
    <div class="footer-col">
      <h4>Product</h4>
      <a href="/">Dashboard</a>
      <a href="/1_Predict">Image Prediction</a>
      <a href="/2_Analytics">Analytics</a>
    </div>
    <div class="footer-col">
      <h4>Resources</h4>
      <a href="/3_Model_Info">Model Information</a>
      <a href="/4_About">About Project</a>
      <a href="/5_History">Prediction History</a>
    </div>
    <div class="footer-col">
      <h4>Project</h4>
      <a href="#">Documentation</a>
      <a href="#">Source Code</a>
      <a href="#">Contact</a>
    </div>
  </div>
  <div class="footer-bottom">
    <div>© 2025 RetinaAI · AI-Based Diabetic Retinopathy Detection</div>
    <div>Built with Streamlit · EfficientNetB0</div>
  </div>
</div>
""")
