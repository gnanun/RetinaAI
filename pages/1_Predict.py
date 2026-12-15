import streamlit as st
import numpy as np
import plotly.express as px
from PIL import Image
from tensorflow.keras.models import load_model
from config import MODEL_PATH, IMAGE_SIZE, DR_CLASSES, DR_DESCRIPTIONS
from utils.prediction import save_prediction
from utils.report_generator import generate_pdf
import os

st.set_page_config(page_title="RetinaAI | Prediction", page_icon="🔬", layout="wide")
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE_DIR / "model" / "final_model.keras"

@st.cache_resource
def get_model():
    if not os.path.isfile(MODEL_PATH):
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
    return load_model(MODEL_PATH)

st.title("🔬 Retinal Image Analysis")
st.write("Upload a retinal fundus image for experimental DR classification.")

uploaded_file = st.file_uploader(
    "Upload retinal image", type=["jpg", "jpeg", "png"]
)

if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")
    left, right = st.columns(2)

    with left:
        st.subheader("Uploaded Image")
        st.image(image, use_container_width=True)

    with right:
        st.subheader("Image Information")
        st.write("Filename:", uploaded_file.name)
        st.write("Dimensions:", f"{image.width} × {image.height}")

    if st.button("🚀 Analyze Retinal Image", type="primary"):
        with st.spinner("Loading model and analyzing image..."):
            model = get_model()
            resized = image.resize(IMAGE_SIZE)
            array = np.asarray(resized, dtype=np.float32)
            array = np.expand_dims(array, axis=0)
            probabilities = model.predict(array, verbose=0)[0]
            predicted_index = int(np.argmax(probabilities))

        grade = DR_CLASSES[predicted_index]
        confidence = float(probabilities[predicted_index])

        save_prediction(uploaded_file.name, grade, confidence)

        st.divider()
        st.subheader("Analysis Result")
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
        fig.update_layout(template="plotly_dark", showlegend=False,
                          yaxis_range=[0, 100])
        st.plotly_chart(fig, use_container_width=True)

        for name, probability in zip(DR_CLASSES, probabilities):
            st.write(f"**{name}** — {probability * 100:.2f}%")
            st.progress(float(probability))

        pdf = generate_pdf(
            uploaded_file.name, grade, probabilities, DR_CLASSES
        )
        st.download_button(
            "📄 Download Prediction Report",
            data=pdf,
            file_name="RetinaAI_Prediction_Report.pdf",
            mime="application/pdf"
        )

        st.warning(
            "Experimental AI prediction only. This is not a medical "
            "diagnosis. The model has limited test performance and "
            "requires clinical validation."
        )
