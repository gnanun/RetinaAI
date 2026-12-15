import streamlit as st

st.set_page_config(page_title="RetinaAI | Model Information", layout="wide")
st.title("🧠 Model Information")
st.subheader("EfficientNetB0 Architecture")

st.write("""
RetinaAI uses EfficientNetB0 with ImageNet pretrained weights.
The feature extraction layers are followed by global average pooling,
dropout and a five-class softmax classification layer.
""")

a,b = st.columns(2)
a.metric("Input Image Size", "224 × 224")
b.metric("Output Classes", "5")

st.subheader("Training Configuration")
st.write("""
- Optimizer: Adam
- Learning rate: 0.0001
- Batch size: 16
- Dropout: 0.4
- Loss: Sparse categorical crossentropy
- Class weighting: Balanced class weights
""")

st.subheader("Evaluation Results")
for name, value in {
    "Test Accuracy":"56.29%",
    "Macro Precision":"43.76%",
    "Macro Recall":"42.31%",
    "Macro F1-score":"38.79%",
    "Weighted F1-score":"50.83%"
}.items():
    st.write(f"**{name}:** {value}")

st.warning("Limited classification performance. Academic research only; not for clinical diagnosis.")
