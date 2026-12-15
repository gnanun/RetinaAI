import streamlit as st

st.set_page_config(page_title="About RetinaAI", layout="wide")
st.title("ℹ️ About RetinaAI")

st.markdown("""
## AI-Based Diabetic Retinopathy Detection

RetinaAI is an academic mini-project that uses deep learning
to classify diabetic retinopathy from retinal fundus images.

### Datasets
- DDR Dataset
- IDRiD Dataset

### Deep Learning Model
- EfficientNetB0
- ImageNet pretrained weights
- Transfer learning
- Five-class classification

### Classification
| Grade | Category |
|---|---|
| 0 | No DR |
| 1 | Mild DR |
| 2 | Moderate DR |
| 3 | Severe DR |
| 4 | Proliferative DR |

### Objective
To develop an AI-assisted research prototype for retinal image analysis.

**Disclaimer:** Educational and research purposes only.
Not a substitute for professional diagnosis.
""")
