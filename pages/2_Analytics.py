import textwrap
import pandas as pd
import plotly.express as px
import streamlit as st

from config import DR_CLASSES, METRICS_PATH
from utils.model_artifacts import (
    load_confusion_matrix,
    load_evaluation_metrics,
    load_model_metadata,
    load_training_history,
)
from utils.navigation import render_top_navigation


st.set_page_config(
    page_title="RetinaAI | Analytics",
    page_icon=":material/bar_chart:",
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
  font-size: 2rem; font-weight: 700; color: var(--text);
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
}
.metric-sub { font-size: 0.78rem; color: var(--text-muted); margin-top: 0.2rem; }

/* CARD */
.card {
  background: var(--surface);
  backdrop-filter: blur(12px);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1.4rem;
  box-shadow: var(--shadow);
  margin-bottom: 1rem;
}
.card h3 {
  font-size: 1rem; font-weight: 600; margin-bottom: 0.8rem;
  display:flex; align-items:center; gap:0.5rem;
}
.card h3 svg { color: var(--accent); }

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
    "target": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>',
    "activity": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>',
    "grid": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/></svg>',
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
  <div class="topbar-left">{icon("eye", 22)} RetinaAI <span class="badge">Analytics</span></div>
  <div class="topbar-right">
    <span class="chip"><span class="status-dot"></span>Classifier artifact</span>
    <span class="chip">{icon("cpu", 15)} EfficientNetB0</span>
    <span class="chip">{icon("layers", 15)} 5 grades</span>
  </div>
</div>
""")

render_top_navigation("Analytics")

# ─────────────────────────────────────────────────────────────
# PAGE CONTENT
# ─────────────────────────────────────────────────────────────
html(f'<div class="page-title">{icon("bar_chart", 28)} Model Analytics</div>')
html('<div class="page-sub">Performance of the trained EfficientNetB0 model.</div>')

metrics = load_evaluation_metrics()
metadata = load_model_metadata()
if metrics:
    metric_labels = {
        "accuracy": "Stored accuracy",
        "balanced_accuracy": "Balanced accuracy",
        "precision_macro": "Macro precision",
        "recall_macro": "Macro recall",
        "sensitivity_macro": "Macro sensitivity",
        "specificity_macro": "Macro specificity",
        "f1_macro": "Macro F1",
        "f1_weighted": "Weighted F1",
        "quadratic_weighted_kappa": "Quadratic weighted kappa",
        "test_loss": "Stored test loss",
    }
    available_metrics = [
        (metric_labels[key], value, key)
        for key, value in metrics.items()
        if key in metric_labels and isinstance(value, (int, float))
    ]
    for row_start in range(0, len(available_metrics), 3):
        metric_columns = st.columns(3)
        for column, (label, value, key) in zip(
            metric_columns,
            available_metrics[row_start : row_start + 3],
        ):
            if (
                key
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
            ):
                rendered_value = f"{float(value) * 100:.2f}%"
            else:
                rendered_value = f"{float(value):.4f}"
            with column:
                html(f"""
                <div class="metric-card">
                  <div class="metric-label">{label}</div>
                  <div class="metric-value">{rendered_value}</div>
                </div>
                """)
    source_split = metadata.get("evaluation_split") if metadata else None
    dataset_name = metadata.get("dataset") if metadata else None
    if source_split or dataset_name:
        st.caption(
            f"Artifact: {METRICS_PATH.name} · "
            f"Split: {source_split or 'unspecified'} · "
            f"Dataset: {dataset_name or 'unspecified'}"
        )
    else:
        st.warning(
            f"Metrics loaded from {METRICS_PATH.name}; dataset and evaluation-split "
            "provenance are not recorded in the available artifact."
        )
    class_metrics = metrics.get("class_metrics")
    if isinstance(class_metrics, dict) and class_metrics:
        st.subheader("Class-wise evaluation")
        class_report = pd.DataFrame.from_dict(class_metrics, orient="index")
        for column in ("precision", "recall", "sensitivity", "specificity", "f1"):
            if column in class_report:
                class_report[column] = class_report[column] * 100
        st.dataframe(class_report, use_container_width=True)
else:
    st.info(f"No evaluation metrics are available at {METRICS_PATH}.")

matrix = load_confusion_matrix()
if matrix is not None:
    html(f'<div class="card"><h3>{icon("grid", 18)} Confusion Matrix</h3>')
    fig = px.imshow(
        matrix,
        x=DR_CLASSES,
        y=DR_CLASSES,
        text_auto=True,
        color_continuous_scale="Blues",
        labels={"x": "Predicted grade", "y": "Actual grade", "color": "Images"},
    )
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#0f172a")
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
else:
    st.info("A valid five-class confusion matrix is not available.")

training_history = load_training_history()
if training_history:
    for metric, title in (
        ("accuracy", "Training and validation accuracy"),
        ("loss", "Training and validation loss"),
    ):
        chart_rows = []
        epoch_offset = 0
        for phase in ("head_training", "fine_tuning"):
            phase_history = training_history.get(phase) or {}
            training_values = phase_history.get(metric, [])
            validation_values = phase_history.get(f"val_{metric}", [])
            for label, values in (
                ("Training", training_values),
                ("Validation", validation_values),
            ):
                chart_rows.extend(
                    {
                        "Epoch": epoch_offset + index + 1,
                        "Metric": f"{phase.replace('_', ' ').title()} · {label}",
                        "Value": value,
                    }
                    for index, value in enumerate(values)
                )
            epoch_offset += max(len(training_values), len(validation_values))
        if chart_rows:
            st.subheader(title)
            fig = px.line(
                pd.DataFrame(chart_rows),
                x="Epoch",
                y="Value",
                color="Metric",
                markers=True,
            )
            fig.update_layout(
                template="plotly_white",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#0f172a"),
            )
            st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Training and validation curves are unavailable until training logs are saved.")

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
