import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(page_title="RetinaAI | Analytics", layout="wide")
st.title("📊 Model Analytics")
st.write("Performance of the trained EfficientNetB0 model.")

results = "/content/drive/MyDrive/DIABETIC RETINOPATHY/DR_PROJECT_RESULTS"

a,b,c = st.columns(3)
a.metric("Test Accuracy", "56.29%")
b.metric("Macro F1-score", "38.79%")
c.metric("Weighted F1-score", "50.83%")

path = os.path.join(results, "confusion_matrix.csv")
if os.path.exists(path):
    cm = pd.read_csv(path, index_col=0)
    st.subheader("Confusion Matrix")
    fig = px.imshow(
        cm, text_auto=True, color_continuous_scale="Blues",
        labels={"x":"Predicted Grade","y":"Actual Grade","color":"Images"}
    )
    fig.update_layout(template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("Confusion matrix file not found.")
st.caption("Metrics are from the current model evaluation.")
