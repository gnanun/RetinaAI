import streamlit as st

st.set_page_config(
    page_title="RetinaAI | Dashboard",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- FORCE VISIBLE TEXT + GLASS UI ----------
st.markdown("""
<style>
/* Base app background & default text */
.stApp {
    background: #0b1110 !important;
    color: #e8f1f8 !important;
}
.stApp * {
    color: #e8f1f8;
}

/* Remove Streamlit default top bar gap & white toolbar */
header[data-testid="stHeader"] {
    background: transparent !important;
    height: 0 !important;
}
[data-testid="stToolbar"] {
    display: none !important;
}
.block-container {
    padding-top: 1rem !important;
    padding-bottom: 1rem !important;
}

/* Sidebar glass + bright text */
[data-testid="stSidebar"] {
    background: rgba(17, 28, 48, 0.88) !important;
    backdrop-filter: blur(12px);
    border-right: 1px solid rgba(79, 195, 247, 0.2);
}
[data-testid="stSidebar"] * {
    color: #e8f1f8 !important;
}
[data-testid="stSidebar"] .stCaption,
[data-testid="stSidebar"] small {
    color: #9fc0da !important;
}
/* Hide auto-generated pages nav so custom sidebar shows cleanly */
[data-testid="stSidebarNav"] {
    display: none !important;
}

/* ---------- TOP HEADER BAR ---------- */
.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(17, 28, 48, 0.75);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(79, 195, 247, 0.28);
    border-radius: 1.6rem;
    padding: 1rem 1.8rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 10px 25px -10px rgba(0, 0, 0, 0.7);
    animation: fadeSlideIn 0.5s ease;
}
.topbar-left {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    font-weight: 700;
    font-size: 1.25rem;
    color: #f1f229 !important;
}
.topbar-left .tag {
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 1px;
    background: rgba(79, 195, 247, 0.18);
    border: 1px solid rgba(79, 195, 247, 0.4);
    color: #4fc3f7 !important;
    padding: 0.25rem 0.7rem;
    border-radius: 20px;
    text-transform: uppercase;
}
.topbar-right {
    display: flex;
    align-items: center;
    gap: 1.4rem;
    font-size: 0.9rem;
    color: #b8d8f0 !important;
    font-weight: 500;
}
.status-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #4fc3f7;
    margin-right: 0.4rem;
    box-shadow: 0 0 8px #4fc3f7;
    animation: blink 2s infinite;
}

/* ---------- HERO ---------- */
.hero {
    background: linear-gradient(120deg, #15345b, #174c63);
    padding: 2.2rem 2.5rem;
    border-radius: 2rem;
    border: 1px solid rgba(79, 195, 247, 0.35);
    box-shadow: 0 15px 30px -10px rgba(0, 0, 0, 0.7);
    margin-bottom: 1.5rem;
    animation: gentleGlow 6s infinite alternate;
}
.hero h1 {
    font-size: 2.6rem;
    font-weight: 700;
    color: #f1f229 !important;
    text-shadow: 0 0 14px rgba(241, 242, 41, 0.45);
    margin-bottom: 0.4rem;
}
.hero h3 {
    font-weight: 500;
    font-size: 1.25rem;
    color: #d6ecff !important;
    margin: 0.5rem 0 0.8rem;
}
.hero p {
    color: #e0f0ff !important;
    max-width: 75%;
    line-height: 1.6;
    font-size: 1rem;
}

/* ---------- SUBHEADERS ---------- */
.subheader-glass {
    font-size: 1.3rem;
    font-weight: 700;
    color: #f1f229 !important;
    display: flex;
    align-items: center;
    gap: 0.7rem;
    margin: 0.5rem 0 1rem;
    border-left: 4px solid #4fc3f7;
    padding-left: 1rem;
}

/* ---------- METRIC CARDS ---------- */
.metric-card {
    background: rgba(23, 36, 58, 0.85);
    backdrop-filter: blur(6px);
    padding: 1.6rem 1.2rem;
    border-radius: 1.8rem;
    border: 1px solid rgba(79, 195, 247, 0.3);
    box-shadow: 0 8px 18px -6px rgba(0, 0, 0, 0.6);
    text-align: center;
    transition: all 0.25s ease;
    animation: cardRise 0.5s ease backwards;
}
.metric-card:hover {
    border-color: #4fc3f7;
    background: rgba(30, 48, 75, 0.95);
    transform: scale(1.02);
}
.metric-label {
    font-size: 0.85rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #9fc0da !important;
    font-weight: 600;
    margin-bottom: 0.6rem;
}
.metric-value {
    font-size: 2.1rem;
    font-weight: 700;
    color: #f1f229 !important;
    text-shadow: 0 0 10px rgba(241, 242, 41, 0.35);
}

/* ---------- STEP CARDS ---------- */
.step-card {
    background: rgba(23, 36, 58, 0.8);
    backdrop-filter: blur(5px);
    padding: 1.6rem 1.4rem;
    border-radius: 1.8rem;
    border: 1px solid rgba(79, 195, 247, 0.25);
    transition: all 0.25s ease;
    min-height: 150px;
}
.step-card:hover {
    border-color: #4fc3f7;
    background: rgba(30, 48, 75, 0.95);
    transform: translateY(-4px);
}
.step-num {
    font-size: 1.5rem;
    font-weight: 700;
    color: #4fc3f7 !important;
    margin-bottom: 0.6rem;
}
.step-text {
    color: #e8f1f8 !important;
    line-height: 1.5;
    font-size: 1rem;
}

/* ---------- CATEGORY PILLS ---------- */
.pill {
    display: inline-block;
    background: rgba(23, 36, 58, 0.85);
    border: 1px solid rgba(79, 195, 247, 0.3);
    padding: 0.65rem 1.3rem;
    border-radius: 3rem;
    color: #e8f1f8 !important;
    margin: 0.3rem;
    font-size: 0.92rem;
    font-weight: 500;
    transition: all 0.2s ease;
}
.pill:hover {
    background: rgba(79, 195, 247, 0.2);
    border-color: #4fc3f7;
    color: #f1f229 !important;
    transform: scale(1.03);
}

/* ---------- WARNING ---------- */
.warning-glass {
    background: rgba(255, 193, 7, 0.12);
    backdrop-filter: blur(4px);
    border: 1px solid rgba(255, 193, 7, 0.5);
    border-radius: 2rem;
    padding: 1rem 1.8rem;
    color: #ffe082 !important;
    font-size: 0.95rem;
    font-weight: 500;
    margin-top: 1.2rem;
    animation: subtlePulse 4s infinite alternate;
}

/* ---------- FOOTER ---------- */
.footer {
    background: rgba(17, 28, 48, 0.7);
    backdrop-filter: blur(14px);
    border: 1px solid rgba(79, 195, 247, 0.25);
    border-radius: 1.6rem;
    padding: 1rem 1.8rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.85rem;
    color: #a9c4da !important;
    margin-top: 2rem;
}
.footer a {
    color: #4fc3f7 !important;
    text-decoration: none;
    margin-left: 1.2rem;
    font-weight: 500;
}
.footer a:hover {
    color: #f1f229 !important;
}

/* Animations */
@keyframes fadeSlideIn {
    0% { opacity: 0; transform: translateY(20px); }
    100% { opacity: 1; transform: translateY(0); }
}
@keyframes cardRise {
    0% { opacity: 0; transform: translateY(15px); }
    100% { opacity: 1; transform: translateY(0); }
}
@keyframes gentleGlow {
    0% { box-shadow: 0 15px 30px -10px rgba(0, 0, 0, 0.6); }
    100% { box-shadow: 0 15px 35px -8px rgba(79, 195, 247, 0.3); }
}
@keyframes subtlePulse {
    0% { border-color: rgba(255, 193, 7, 0.35); }
    100% { border-color: rgba(255, 193, 7, 0.75); }
}
@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.35; }
}
</style>

<!-- TOP HEADER BAR -->
<div class="topbar">
  <div class="topbar-left">👁️ RetinaAI <span class="tag">Dashboard</span></div>
  <div class="topbar-right">
    <span><span class="status-dot"></span>Model: EfficientNetB0</span>
    <span>📊 5 Grades</span>
    <span>🧪 Research</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ---------- SIDEBAR ----------
with st.sidebar:
    st.title("👁️ RetinaAI")
    st.caption("AI-Powered Retinal Analysis")
    st.divider()
    st.page_link("app.py", label="Dashboard", icon="🏠")
    st.page_link("pages/1_Predict.py", label="Image Prediction", icon="🔬")
    st.page_link("pages/2_Analytics.py", label="Analytics", icon="📊")
    st.page_link("pages/3_Model_Info.py", label="Model Information", icon="🧠")
    st.page_link("pages/4_About.py", label="About Project", icon="ℹ️")
    st.page_link("pages/5_History.py", label="Prediction History", icon="📜")

# ---------- HERO ----------
st.markdown("""
<div class="hero">
  <h1>Welcome to RetinaAI 👁️</h1>
  <h3>Diabetic Retinopathy Detection System</h3>
  <p>Analyze retinal fundus images using a deep learning model based on EfficientNetB0.</p>
</div>
""", unsafe_allow_html=True)

# ---------- PROJECT OVERVIEW ----------
st.markdown('<div class="subheader-glass"><i>📊</i> Project Overview</div>', unsafe_allow_html=True)
cols = st.columns(3)
cards = [
    ("Classification Grades", "5", "0.05s"),
    ("Test Accuracy", "56.29%", "0.15s"),
    ("Architecture", "EfficientNetB0", "0.25s"),
]
for col, (label, value, delay) in zip(cols, cards):
    col.markdown(f"""
    <div class="metric-card" style="animation-delay:{delay};">
      <div class="metric-label">{label}</div>
      <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- HOW IT WORKS ----------
st.markdown('<div class="subheader-glass"><i>⚙️</i> How RetinaAI Works</div>', unsafe_allow_html=True)
cols = st.columns(3)
steps = [
    ("01 📤", "Upload a retinal fundus image."),
    ("02 🧠", "The trained AI model analyzes the image."),
    ("03 📊", "View the predicted grade and probabilities."),
]
for col, (num, text) in zip(cols, steps):
    col.markdown(f"""
    <div class="step-card">
      <div class="step-num">{num}</div>
      <div class="step-text">{text}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------- CATEGORIES ----------
st.markdown('<div class="subheader-glass"><i>🏷️</i> Classification Categories</div>', unsafe_allow_html=True)
pills = ["No DR", "Mild DR", "Moderate DR", "Severe DR", "Proliferative DR"]
pills_html = "".join(
    f'<span class="pill">● Grade {i} — {name}</span>' for i, name in enumerate(pills)
)
st.markdown(pills_html, unsafe_allow_html=True)

# ---------- WARNING ----------
st.markdown("""
<div class="warning-glass">
⚠️ Research prototype only. Predictions are not medical diagnoses
and must not be used to make clinical decisions.
</div>
""", unsafe_allow_html=True)

# ---------- FOOTER ----------
st.markdown("""
<div class="footer">
  <div>👁️ © 2025 RetinaAI — AI-Based Diabetic Retinopathy Detection</div>
  <div>
    <a href="#">📚 Documentation</a>
    <a href="#">💻 GitHub</a>
    <a href="#">✉️ Contact</a>
  </div>
</div>
""", unsafe_allow_html=True)
