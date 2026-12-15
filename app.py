import streamlit as st

st.set_page_config(
    page_title="RetinaAI | Dashboard",
    page_icon="👁️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {background:#0b1220;color:#f1f5f9;}
[data-testid="stSidebar"] {background:#111c30;}
.block-container {padding-top:2rem;}
.hero {
 background:linear-gradient(120deg,#15345b,#174c63);
 padding:32px;border-radius:18px;margin-bottom:25px;
}
.metric-card {
 background:#17243a;padding:22px;border-radius:14px;
 border:1px solid #263750;
}
</style>
""", unsafe_allow_html=True)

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

st.markdown("""
<div class="hero">
<h1>Welcome to RetinaAI 👁️</h1>
<h3>Diabetic Retinopathy Detection System</h3>
<p>Analyze retinal fundus images using a deep learning model
based on EfficientNetB0.</p>
</div>
""", unsafe_allow_html=True)

st.subheader("Project Overview")
a,b,c = st.columns(3)
a.metric("Classification Grades", "5")
b.metric("Test Accuracy", "56.29%")
c.metric("Architecture", "EfficientNetB0")

st.divider()
st.subheader("How RetinaAI Works")
a,b,c = st.columns(3)
a.markdown("### 01 📤")
a.write("Upload a retinal fundus image.")
b.markdown("### 02 🧠")
b.write("The trained AI model analyzes the image.")
c.markdown("### 03 📊")
c.write("View the predicted grade and probabilities.")

st.divider()
st.subheader("Classification Categories")
for i, name in enumerate(
    ["No DR", "Mild DR", "Moderate DR", "Severe DR", "Proliferative DR"]
):
    st.write(f"**Grade {i} — {name}**")

st.warning(
    "Research prototype only. Predictions are not medical diagnoses "
    "and must not be used to make clinical decisions."
)
st.caption("RetinaAI | AI-Based Diabetic Retinopathy Detection")
