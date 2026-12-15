import streamlit as st

st.set_page_config(
    page_title="RetinaAI | Dashboard",
    page_icon="👁️",
    layout="wide"
)

# ---------- GLOBAL GLASS STYLES + HEADER + FOOTER ----------
st.markdown("""
<style>
.stApp {background:#0b1110;color:#f1f229;}
[data-testid="stSidebar"] {background:rgba(17,28,48,0.75);backdrop-filter:blur(10px);}
.block-container {padding-top:1.2rem;padding-bottom:1rem;}

/* Header bar */
.topbar {
  display:flex;align-items:center;justify-content:space-between;
  background:rgba(17,28,48,0.6);backdrop-filter:blur(14px);
  border:1px solid rgba(79,195,247,0.2);border-radius:1.6rem;
  padding:0.9rem 1.8rem;margin-bottom:1.2rem;
  box-shadow:0 10px 25px -10px rgba(0,0,0,0.6);
  animation:fadeSlideIn 0.5s ease;
}
.topbar-left {display:flex;align-items:center;gap:0.8rem;font-weight:700;font-size:1.25rem;color:#f1f229;}
.topbar-left .tag {
  font-size:0.65rem;font-weight:600;letter-spacing:1px;
  background:rgba(79,195,247,0.15);border:1px solid rgba(79,195,247,0.3);
  color:#4fc3f7;padding:0.2rem 0.6rem;border-radius:20px;margin-left:0.4rem;
  text-transform:uppercase;
}
.topbar-right {display:flex;align-items:center;gap:1.2rem;font-size:0.85rem;color:#a9c4da;font-weight:500;}
.status-dot {
  display:inline-block;width:8px;height:8px;border-radius:50%;
  background:#4fc3f7;margin-right:0.4rem;box-shadow:0 0 8px #4fc3f7;
  animation:blink 2s infinite;
}

/* Hero */
.hero {
  background:linear-gradient(120deg,rgba(21,52,91,0.85),rgba(23,76,99,0.85));
  backdrop-filter:blur(4px);padding:2rem 2.5rem;border-radius:2rem;
  border:1px solid rgba(79,195,247,0.25);
  box-shadow:0 15px 30px -10px rgba(0,0,0,0.6);
  margin-bottom:1.5rem;animation:gentleGlow 6s infinite alternate;
}
.hero h1 {font-size:2.6rem;font-weight:700;color:#f1f229;text-shadow:0 0 12px rgba(241,242,41,0.4);}
.hero h3 {font-weight:500;font-size:1.2rem;color:#b8d8f0;margin:0.5rem 0 0.8rem;}
.hero p {color:#cfdfee;max-width:70%;line-height:1.5;}

/* Metric cards */
.metric-card {
  background:rgba(23,36,58,0.75);backdrop-filter:blur(6px);
  padding:1.6rem 1.2rem;border-radius:1.8rem;
  border:1px solid rgba(79,195,247,0.2);
  box-shadow:0 8px 18px -6px rgba(0,0,0,0.5);
  text-align:center;transition:all 0.25s ease;
  animation:cardRise 0.5s ease backwards;
}
.metric-card:hover {
  border-color:#4fc3f7;background:rgba(30,48,75,0.85);
  transform:scale(1.02);
}
.metric-label {font-size:0.85rem;text-transform:uppercase;letter-spacing:1px;color:#92b3d1;margin-bottom:0.6rem;}
.metric-value {font-size:2rem;font-weight:700;color:#f1f229;text-shadow:0 0 10px rgba(241,242,41,0.3);}

/* Step cards */
.step-card {
  background:rgba(23,36,58,0.6);backdrop-filter:blur(5px);
  padding:1.6rem 1.4rem;border-radius:1.8rem;
  border:1px solid rgba(79,195,247,0.15);
  transition:all 0.25s ease;
}
.step-card:hover {
  border-color:#4fc3f7;background:rgba(30,48,75,0.8);
  transform:translateY(-4px);
}
.step-num {font-size:1.5rem;font-weight:700;color:#4fc3f7;}
.step-text {color:#ccdef0;line-height:1.4;margin-top:0.4rem;}

/* Category pills */
.pill {
  display:inline-block;background:rgba(23,36,58,0.75);
  border:1px solid rgba(79,195,247,0.25);
  padding:0.6rem 1.2rem;border-radius:3rem;
  color:#d4e6f5;margin:0.25rem;font-size:0.9rem;
  transition:all 0.2s ease;
}
.pill:hover {
  background:rgba(79,195,247,0.15);border-color:#4fc3f7;
  color:#f1f229;transform:scale(1.02);
}

/* Warning */
.warning-glass {
  background:rgba(255,193,7,0.08);backdrop-filter:blur(4px);
  border:1px solid rgba(255,193,7,0.35);border-radius:2rem;
  padding:1rem 1.8rem;color:#ffd966;font-size:0.92rem;
  margin-top:1rem;animation:subtlePulse 4s infinite alternate;
}

/* Footer */
.footer {
  background:rgba(17,28,48,0.55);backdrop-filter:blur(14px);
  border:1px solid rgba(79,195,247,0.18);border-radius:1.6rem;
  padding:1rem 1.8rem;display:flex;justify-content:space-between;
  font-size:0.8rem;color:#8aa9c2;margin-top:1.5rem;
  animation:fadeSlideIn 0.7s ease;
}
.footer-right a {color:#8aa9c2;text-decoration:none;margin-left:1.2rem;}
.footer-right a:hover {color:#f1f229;}

@keyframes fadeSlideIn {0%{opacity:0;transform:translateY(20px);}100%{opacity:1;transform:translateY(0);}}
@keyframes cardRise {0%{opacity:0;transform:translateY(15px);}100%{opacity:1;transform:translateY(0);}}
@keyframes gentleGlow {
  0%{box-shadow:0 15px 30px -10px rgba(0,0,0,0.6);}
  100%{box-shadow:0 15px 35px -8px rgba(79,195,247,0.25);}
}
@keyframes subtlePulse {
  0%{border-color:rgba(255,193,7,0.25);}
  100%{border-color:rgba(255,193,7,0.6);}
}
@keyframes blink {0%,100%{opacity:1;}50%{opacity:0.4;}}
</style>

<div class="topbar">
  <div class="topbar-left">👁️ RetinaAI <span class="tag">Dashboard</span></div>
  <div class="topbar-right">
    <span><span class="status-dot"></span>Model: EfficientNetB0</span>
    <span>📊 5 Grades</span>
    <span>👤 Research</span>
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

# ---------- OVERVIEW ----------
st.subheader("Project Overview")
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

st.divider()

# ---------- HOW IT WORKS ----------
st.subheader("How RetinaAI Works")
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

st.divider()

# ---------- CATEGORIES ----------
st.subheader("Classification Categories")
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
  <div class="footer-right">
    <a href="#">📚 Documentation</a>
    <a href="#">💻 GitHub</a>
    <a href="#">✉️ Contact</a>
  </div>
</div>
""", unsafe_allow_html=True)
