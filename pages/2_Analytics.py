
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="RetinaAI | Analytics", layout="wide")
st.title("📊 Model Analytics")
st.write("Performance of the trained EfficientNetB0 model.")

# GitHub repository path
BASE_DIR = Path(__file__).resolve().parents[1]
RESULTS_DIR = BASE_DIR / "model"

a, b, c = st.columns(3)
a.metric("Test Accuracy", "56.29%")
b.metric("Macro F1-score", "38.79%")
c.metric("Weighted F1-score", "50.83%")

# Load confusion matrix
path = RESULTS_DIR / "confusion_matrix.csv"

if path.exists():
    cm = pd.read_csv(path, index_col=0)

    st.subheader("Confusion Matrix")

    fig = px.imshow(
        cm,
        text_auto=True,
        color_continuous_scale="Blues",
        labels={
            "x": "Predicted Grade",
            "y": "Actual Grade",
            "color": "Images"
        }
    )

    fig.update_layout(template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)

else:
    st.error(f"Confusion matrix not found: {path}")

st.caption("Metrics are from the current model evaluation.")
