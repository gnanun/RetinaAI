import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="RetinaAI | History", layout="wide")
st.title("📜 Prediction History")

history_file = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "prediction_history.csv"
)

if os.path.exists(history_file):
    history = pd.read_csv(history_file)
    st.metric("Total Predictions", len(history))
    st.dataframe(history, use_container_width=True)
    st.download_button(
        "Download History CSV",
        history.to_csv(index=False),
        file_name="retinaai_prediction_history.csv",
        mime="text/csv"
    )
else:
    st.info("No predictions recorded yet.")
