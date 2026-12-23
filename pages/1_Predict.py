import textwrap
import io
import uuid
import plotly.express as px
from PIL import Image
import streamlit as st

from config import DR_CLASSES, DR_DESCRIPTIONS, MODEL_PATH
from utils.image_preprocessing import enhance_retina
from utils.image_validation import (
    assess_image_quality,
    detect_fundus_image,
    render_quality_report,
    validate_file,
    validate_image_dimensions,
)
from utils.fundus_detector import predict_fundus_probability
from utils.gradcam import generate_gradcam, visualize_gradcam
from utils.model_pipeline import load_model, predict_dr
from utils.history_manager import create_screening_record, save_report_file
from utils.model_artifacts import load_model_metadata
from utils.navigation import render_top_navigation
from utils.report_generator import generate_pdf_report, generate_professional_report
from utils.patient_manager import create_screening_session, search_patients
from utils.recommendation_engine import recommend_next_steps

# ─────────────────────────────────────────────────────────────
# AUTH GATE
# ─────────────────────────────────────────────────────────────


st.set_page_config(
    page_title="RetinaAI | Image Prediction",
    page_icon=":material/biotech:",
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
html(f"""
<div class="topbar">
  <div class="topbar-left">{icon("eye", 22)} RetinaAI <span class="badge">Image Prediction</span></div>
  <div class="topbar-right">
    <span class="chip"><span class="status-dot"></span>Local application</span>
    <span class="chip">{icon("cpu", 15)} EfficientNetB0</span>
    <span class="chip">{icon("layers", 15)} 5 grades</span>
  </div>
</div>
""")

render_top_navigation("Image Prediction")

# ─────────────────────────────────────────────────────────────
# PAGE CONTENT
# ─────────────────────────────────────────────────────────────
@st.cache_resource
def get_model():
    return load_model(MODEL_PATH)

html(f'<div class="page-title">{icon("microscope", 28)} Retinal Image Analysis</div>')
html('<div class="page-sub">Upload a retinal fundus image or capture one with your camera for experimental DR classification.</div>')
st.warning(
    "Generated PDF reports include the original and enhanced images and are stored "
    "locally with your screening history."
)

# ─────────────────────────────────────────────────────────────
# STEP 1 — SELECT PATIENT
# ─────────────────────────────────────────────────────────────
st.subheader("Step 1 · Select a patient")
patients = search_patients("")
patient_options = {
    f"{patient['patient_id']} — {patient['full_name']}": patient
    for patient in patients
}
if patient_options:
    selected_patient_label = st.selectbox(
        "Registered patient",
        list(patient_options),
    )
    selected_patient = patient_options[selected_patient_label]
else:
    st.info("No registered patients yet. Register a patient before starting a screening.")
    selected_patient = None

if selected_patient:
    st.caption(
        f"Screening for {selected_patient['full_name']} "
        f"(Consent: {'recorded' if selected_patient['consent_image_processing'] and selected_patient['consent_data_storage'] else 'incomplete'})"
    )

st.subheader("Step 2 · Examination details")
from datetime import date
examination_col1, examination_col2 = st.columns(2)
with examination_col1:
    screening_date = st.date_input("Screening date", value=date.today())
    screening_centre = st.text_input("Screening centre")
    eye_examined = st.radio("Eye examined", ["Right", "Left", "Both"], horizontal=True)
with examination_col2:
    referring_provider = st.text_input("Referring healthcare provider")
    diabetes_history = st.text_area("Diabetes history", height=90)
    screening_operator = st.text_input("Screening operator")
examination_notes = st.text_area("Additional examination notes")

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
    try:
        contents = validate_file(uploaded_file, filename=source_name)
        with Image.open(io.BytesIO(contents)) as decoded_image:
            validate_image_dimensions(decoded_image)
            image = decoded_image.convert("RGB")
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        st.error(f"Unable to use this image: {error}")
        image = None

    if image is not None:
        enhanced_image = enhance_retina(image)
        original_column, enhanced_column = st.columns(2)
        with original_column:
            html(f'<div class="card"><h3>{icon("eye", 18)} Original Image</h3>')
            st.image(image, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        with enhanced_column:
            html(f'<div class="card"><h3>{icon("sparkles", 18)} Preview Enhancement</h3>')
            st.image(enhanced_image, use_container_width=True)
            st.caption("Preview only; enhancement is not applied to model input.")
            st.markdown("</div>", unsafe_allow_html=True)

        st.write("**Source:**", "Camera capture" if source == "Take a photo" else "File upload")
        st.write("**Filename:**", source_name)
        st.write("**Dimensions:**", f"{image.width} × {image.height}")

        quality = assess_image_quality(image)
        render_quality_report(quality)
        try:
            fundus_check = detect_fundus_image(
                image,
                predict_fundus_probability,
            )
        except (FileNotFoundError, OSError, RuntimeError, ValueError) as error:
            fundus_check = {
                "available": False,
                "is_fundus": None,
                "confidence": None,
                "message": f"Fundus-image detection is unavailable: {error}",
            }

        if not fundus_check["available"]:
            st.warning(
                f"{fundus_check['message']} Classification is disabled until a "
                "separately trained and validated fundus detector is configured."
            )
        elif not fundus_check["is_fundus"]:
            st.error(fundus_check["message"])

        consent_ready = bool(
            selected_patient
            and selected_patient["consent_image_processing"]
            and selected_patient["consent_data_storage"]
        )
        can_analyze = (
            consent_ready
            and quality["valid"]
            and fundus_check["available"]
            and fundus_check["is_fundus"]
            and eye_examined in {"Right", "Left"}
        )
        if eye_examined == "Both":
            st.warning(
                "Both-eye analysis is not enabled yet. Upload and analyze the right "
                "or left eye separately until independent bilateral image capture "
                "is implemented."
            )
        if st.button("Analyze Retinal Image", type="primary", disabled=not can_analyze):
            with st.spinner("Loading model and analyzing image..."):
                try:
                    model = get_model()
                    metadata = load_model_metadata()
                    calibration_temperature = (
                        float(metadata["calibration_temperature"])
                        if metadata and metadata.get("calibration_temperature") is not None
                        else 1.0
                    )
                    prediction = predict_dr(
                        model,
                        image,
                        temperature=calibration_temperature,
                    )
                except (FileNotFoundError, OSError, RuntimeError, ValueError) as error:
                    st.error(f"Unable to run classification: {error}")
                    st.stop()

                probabilities = prediction["probabilities"]
                predicted_index = prediction["predicted_index"]
                gradcam_image = None
                try:
                    heatmap = generate_gradcam(
                        model,
                        image,
                        class_index=predicted_index,
                    )
                    gradcam_image = visualize_gradcam(image, heatmap)
                except (RuntimeError, ValueError) as error:
                    st.info(f"Grad-CAM visualization unavailable: {error}")

            grade = DR_CLASSES[predicted_index]
            confidence = float(probabilities[predicted_index])
            st.divider()
            html(f'<div class="section-title">{icon("bar_chart", 20)} Analysis Result</div>')
            if prediction["reliability"]["reliable"]:
                st.success(f"Predicted Grade: {grade}")
            else:
                st.warning(f"Uncertain model output: {grade}")
            probability_label = (
                "Temperature-scaled class probability"
                if metadata and metadata.get("calibration_temperature") is not None
                else "Uncalibrated maximum class probability"
            )
            st.metric(probability_label, f"{confidence * 100:.2f}%")
            st.info(DR_DESCRIPTIONS[predicted_index])
            st.caption(prediction["reliability"]["message"])
            recommendation = recommend_next_steps(
                grade,
                image_quality_status="passed" if quality["valid"] else "needs_review",
                uncertain=not prediction["reliability"]["reliable"],
                missing_eye=False,
            )
            st.subheader("Responsible next steps")
            st.write("**Screening interpretation:**", recommendation["interpretation"])
            st.write("**Recommended next action:**", recommendation["action"])
            st.write("**Suggested specialist:**", recommendation["specialist"])
            st.write("**Referral urgency:**", recommendation["urgency"])
            st.caption(recommendation["reason"])
            st.caption("These recommendations are screening guidance, not a definitive diagnosis.")
            if gradcam_image is not None:
                st.subheader("Grad-CAM explanation")
                st.image(
                    gradcam_image,
                    caption=(
                        "Highlighted regions influenced this model output; "
                        "they do not prove lesion presence."
                    ),
                    use_container_width=True,
                )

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

            screening_id = uuid.uuid4().hex
            model_version = (
                metadata.get("version", MODEL_PATH.stem)
                if metadata
                else MODEL_PATH.stem
            )
            screening_record = None
            if selected_patient:
                screening_record = create_screening_session(
                    selected_patient["patient_id"],
                    "local",
                    screening_date=screening_date,
                    screening_centre=screening_centre,
                    referring_provider=referring_provider,
                    diabetes_history=diabetes_history,
                    eye_examined=eye_examined,
                    examination_notes=examination_notes,
                    screening_operator=screening_operator,
                )
                screening_record["screening_id"] = screening_record["screening_id"]
                screening_id = screening_record["screening_id"]

            assessment = {
                "grade": grade,
                "confidence_text": f"{confidence * 100:.2f}%",
                "probabilities": [float(value) for value in probabilities],
                "classes": DR_CLASSES,
                "quality_status": "Basic technical checks passed",
                "validated_findings": "No validated lesion or anatomical findings available",
                "original_image": image,
                "enhanced_image": enhanced_image,
            }
            pdf = generate_professional_report(
                patient=selected_patient,
                screening={
                    **(screening_record or {}),
                    "quality_status": "Basic technical checks passed",
                    "overall_status": "AI screening output - clinician review pending",
                    "model_version": model_version,
                    "ai_findings": "AI grade output only; not clinically confirmed",
                },
                right_assessment=assessment if eye_examined in {"Right", "Both"} else {},
                left_assessment=assessment if eye_examined == "Left" else {},
                recommendation=recommendation,
            )
            report_path = save_report_file(screening_id, pdf.getvalue())
            create_screening_record(
                user_id="local",
                image_name=source_name,
                predicted_grade=grade,
                confidence=confidence,
                quality_status="passed",
                model_version=(
                    metadata.get("version", MODEL_PATH.stem)
                    if metadata
                    else MODEL_PATH.stem
                ),
                report_path=report_path,
                screening_id=screening_id,
                probabilities=[float(value) for value in probabilities],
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
