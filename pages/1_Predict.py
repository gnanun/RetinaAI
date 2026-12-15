import os
import textwrap
from pathlib import Path
import numpy as np
import plotly.express as px
from PIL import Image
from tensorflow.keras.models import load_model
import streamlit as st

from config import IMAGE_SIZE, DR_CLASSES, DR_DESCRIPTIONS
from utils.prediction import save_prediction
from utils.report_generator import generate_pdf
from auth import require_login

# ─────────────────────────────────────────────────────────────
# AUTH GATE
# ─────────────────────────────────────────────────────────────


st.set_page_config(
    page_title="RetinaAI | Image Prediction",
    page_icon=":material/biotech:",
    layout="wide",
    initial_sidebar_state="expanded"
)
require_login()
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
  max-width: 1280px !important;
}
header[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stToolbar"] { display: none !important; }

/* SIDEBAR */
[data-testid="stSidebar"] {
  background: rgba(255,255,255,0.92) !important;
  backdrop-filter: blur(18px);
  border-right: 1px solid var(--border);
  display: block !important;
  visibility: visible !important;
  min-width: 260px !important;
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

/* TOP NAVBAR — native st.page_link pills */
div[data-testid="stPageLink"] {
  margin: 0 !important;
  padding: 0 !important;
}
div[data-testid="stPageLink"] a {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  gap: 0.4rem !important;
  padding: 0.6rem 0.9rem !important;
  border-radius: 12px !important;
  font-size: 0.84rem !important;
  font-weight: 600 !important;
  color: #64748b !important;
  background: rgba(255,255,255,0.75) !important;
  border: 1px solid rgba(15,23,42,0.08) !important;
  box-shadow: 0 4px 12px rgba(15,23,42,0.04) !important;
  text-decoration: none !important;
  transition: all 0.18s ease !important;
  white-space: nowrap !important;
}
div[data-testid="stPageLink"] a:hover {
  background: rgba(14,165,233,0.10) !important;
  color: #0ea5e9 !important;
  border-color: rgba(14,165,233,0.30) !important;
}
div[data-testid="stPageLink"] a[aria-current="page"] {
  background: linear-gradient(120deg, #0ea5e9, #14b8a6) !important;
  color: #ffffff !important;
  border-color: transparent !important;
  box-shadow: 0 6px 16px -4px rgba(14,165,233,0.45) !important;
}
div[data-testid="stPageLink"] a[aria-current="page"] * {
  color: #ffffff !important;
}
div[data-testid="stPageLink"] a span[data-testid="stIconMaterial"] {
  color: inherit !important;
  font-size: 1.05rem !important;
}

/* PAGE HEADER / CARDS */
.page-title {
  font-size: 1.9rem; font-weight: 700; letter-spacing: -0.03em;
  display:flex; align-items:center; gap:0.6rem; margin-bottom: 0.2rem;
}
.page-sub { font-size: 0.95rem; color: var(--text-muted); margin-bottom: 1.4rem; }

.section-title {
  font-size: 1.15rem; font-weight: 700; color: var(--text);
  display:flex; align-items:center; gap:0.6rem;
  margin: 0.4rem 0 1rem; letter-spacing: -0.01em;
}
.section-title svg { color: var(--accent); }

.card, .result-card {
  background: var(--surface);
  backdrop-filter: blur(12px);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1.4rem;
  box-shadow: var(--shadow);
  margin-bottom: 1rem;
}
.card h3, .result-card h3 {
  font-size: 1rem; font-weight: 600; margin-bottom: 0.8rem;
  display:flex; align-items:center; gap:0.5rem;
}
.card h3 svg, .result-card h3 svg { color: var(--accent); }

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

/* Streamlit widget overrides */
.stButton > button {
  background: linear-gradient(120deg, #0ea5e9, #14b8a6) !important;
  color: #fff !important;
  border: none !important;
  border-radius: 14px !important;
  font-weight: 600 !important;
  padding: 0.6rem 1.4rem !important;
  box-shadow: 0 6px 18px -4px rgba(14,165,233,0.4) !important;
  transition: transform 0.15s ease;
}
.stButton > button:hover { transform: translateY(-2px); }

.stDownloadButton > button {
  background: linear-gradient(120deg, #0ea5e9, #14b8a6) !important;
  color: #fff !important;
  border: none !important;
  border-radius: 14px !important;
  font-weight: 600 !important;
  padding: 0.6rem 1.4rem !important;
  box-shadow: 0 6px 18px -4px rgba(14,165,233,0.4) !important;
}

[data-testid="stFileUploader"] {
  background: var(--surface);
  border: 1px dashed rgba(14,165,233,0.45);
  border-radius: 16px;
  padding: 1rem;
}
[data-testid="stCameraInput"] {
  background: var(--surface);
  border: 1px dashed rgba(20,184,166,0.45);
  border-radius: 16px;
  padding: 1rem;
}
.stProgress > div > div > div { background: linear-gradient(90deg, #0ea5e9, #14b8a6) !important; }
[data-testid="stAlert"] { border-radius: 14px !important; }

/* Radio selector styling */
div[role="radiogroup"] {
  gap: 0.6rem !important;
}
div[role="radiogroup"] label {
  background: rgba(255,255,255,0.8) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
  padding: 0.5rem 1rem !important;
  font-weight: 600 !important;
  font-size: 0.86rem !important;
  transition: all 0.18s ease;
}
div[role="radiogroup"] label:hover {
  border-color: rgba(14,165,233,0.4) !important;
  background: rgba(14,165,233,0.08) !important;
}

@media (max-width: 900px) {
  .footer-grid { grid-template-columns: 1fr 1fr; }
}
@media (max-width: 600px) {
  .footer-grid { grid-template-columns: 1fr; }
  .footer-bottom { flex-direction: column; gap: 0.6rem; align-items: flex-start; }
  .topbar { flex-direction: column; gap: 0.6rem; align-items: flex-start; }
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
    "camera": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/></svg>',
    "upload": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" x2="12" y1="3" y2="15"/></svg>',
}

def icon(name, size=20):
    svg = ICONS.get(name, "")
    return svg.replace('width="20"', f'width="{size}"').replace('height="20"', f'height="{size}"')

def html(s):
    st.markdown(textwrap.dedent(s).strip(), unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# HEADER + TOP NAVBAR
# ─────────────────────────────────────────────────────────────
user = st.session_state.get("user", "user")
html(f"""
<div class="topbar">
  <div class="topbar-left">{icon("eye", 22)} RetinaAI <span class="badge">Image Prediction</span></div>
  <div class="topbar-right">
    <span class="chip"><span class="status-dot"></span>{user}</span>
    <span class="chip">{icon("cpu", 15)} EfficientNetB0</span>
    <span class="chip">{icon("layers", 15)} 5 grades</span>
  </div>
</div>
""")

nav_cols = st.columns(6, gap="small")
nav_items = [
    ("app.py", "Dashboard", ":material/home:"),
    ("pages/1_Predict.py", "Image Prediction", ":material/biotech:"),
    ("pages/2_Analytics.py", "Analytics", ":material/bar_chart:"),
    ("pages/3_Model_Info.py", "Model Information", ":material/psychology:"),
    ("pages/4_About.py", "About Project", ":material/info:"),
    ("pages/5_History.py", "Prediction History", ":material/history:"),
]
for col, (path, label, ic) in zip(nav_cols, nav_items):
    with col:
        st.page_link(path, label=label, icon=ic, use_container_width=True)

# ─────────────────────────────────────────────────────────────
# SIDEBAR (with logout)
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    html(f"""
    <div class="sb-brand">{icon("eye", 26)} RetinaAI</div>
    <div class="sb-sub">AI-Powered Retinal Analysis</div>
    """)
    st.divider()
    st.page_link("app.py", label="Dashboard", icon=":material/home:")
    st.page_link("pages/1_Predict.py", label="Image Prediction", icon=":material/biotech:")
    st.page_link("pages/2_Analytics.py", label="Analytics", icon=":material/bar_chart:")
    st.page_link("pages/3_Model_Info.py", label="Model Information", icon=":material/psychology:")
    st.page_link("pages/4_About.py", label="About Project", icon=":material/info:")
    st.page_link("pages/5_History.py", label="Prediction History", icon=":material/history:")
    st.divider()
    st.caption(f"Signed in as **{user}**")
    if st.button("Log out", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.user = ""
        st.rerun()

# ─────────────────────────────────────────────────────────────
# PAGE CONTENT
# ─────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE_DIR / "model" / "final_model.keras"

@st.cache_resource
def get_model():
    if not os.path.isfile(MODEL_PATH):
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
    return load_model(MODEL_PATH)

html(f'<div class="page-title">{icon("microscope", 28)} Retinal Image Analysis</div>')
html('<div class="page-sub">Upload a retinal fundus image or capture one with your camera for experimental DR classification.</div>')

# ─────────────────────────────────────────────────────────────
# IMAGE SOURCE SELECTOR — File upload OR Camera capture
# ─────────────────────────────────────────────────────────────
source = st.radio(
    "Choose image source",
    ["Upload from file", "Take a photo"],
    horizontal=True,
    label_visibility="collapsed"
)

uploaded_file = None
source_name = "image.jpg"

if source == "Upload from file":
    uploaded_file = st.file_uploader(
        "Drag & drop or browse a retinal image",
        type=["jpg", "jpeg", "png"]
    )
    if uploaded_file:
        source_name = uploaded_file.name
else:
    uploaded_file = st.camera_input("Take a photo of the retinal image")
    if uploaded_file:
        source_name = "camera_capture.jpg"

# ─────────────────────────────────────────────────────────────
# PROCESS IMAGE (same flow for file & camera)
# ─────────────────────────────────────────────────────────────
if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")
    left, right = st.columns(2)

    with left:
        html(f'<div class="card"><h3>{icon("eye", 18)} Selected Image</h3>')
        st.image(image, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        html(f'<div class="card"><h3>{icon("info", 18)} Image Information</h3>')
        st.write("**Source:**", "Camera capture" if source == "Take a photo" else "File upload")
        st.write("**Filename:**", source_name)
        st.write("**Dimensions:**", f"{image.width} × {image.height}")
        st.markdown("</div>", unsafe_allow_html=True)

    if st.button("Analyze Retinal Image", type="primary"):
        with st.spinner("Loading model and analyzing image..."):
            model = get_model()
            resized = image.resize(IMAGE_SIZE)
            array = np.asarray(resized, dtype=np.float32)
            array = np.expand_dims(array, axis=0)
            probabilities = model.predict(array, verbose=0)[0]
            predicted_index = int(np.argmax(probabilities))

        grade = DR_CLASSES[predicted_index]
        confidence = float(probabilities[predicted_index])

        save_prediction(source_name, grade, confidence)

        st.divider()
        html(f'<div class="section-title">{icon("bar_chart", 20)} Analysis Result</div>')

        st.success(f"Predicted Grade: {grade}")
        st.metric("Model Confidence", f"{confidence * 100:.2f}%")
        st.info(DR_DESCRIPTIONS[predicted_index])

        chart_data = {
            "DR Grade": DR_CLASSES,
            "Probability (%)": probabilities * 100
        }
        fig = px.bar(
            chart_data, x="DR Grade", y="Probability (%)",
            color="DR Grade", text_auto=".2f",
            title="Prediction Probability Distribution"
        )
        fig.update_layout(
            template="plotly_white",
            showlegend=False,
            yaxis_range=[0, 100],
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#0f172a")
        )
        st.plotly_chart(fig, use_container_width=True)

        for name, probability in zip(DR_CLASSES, probabilities):
            st.write(f"**{name}** — {probability * 100:.2f}%")
            st.progress(float(probability))

        pdf = generate_pdf(
            source_name, grade, probabilities, DR_CLASSES
        )
        st.download_button(
            "Download Prediction Report",
            data=pdf,
            file_name="RetinaAI_Prediction_Report.pdf",
            mime="application/pdf"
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
      <a href="/Predict">Image Prediction</a>
      <a href="/Analytics">Analytics</a>
    </div>
    <div class="footer-col">
      <h4>Resources</h4>
      <a href="/Model_Info">Model Information</a>
      <a href="/About">About Project</a>
      <a href="/History">Prediction History</a>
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
