import os

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = "/content/drive/MyDrive/DIABETIC RETINOPATHY/DR_PROJECT_RESULTS/final_model.keras"
IMAGE_SIZE = (224, 224)
APP_TITLE = "RetinaAI"

DR_CLASSES = [
    "No DR", "Mild DR", "Moderate DR",
    "Severe DR", "Proliferative DR"
]

DR_DESCRIPTIONS = [
    "No visible signs of diabetic retinopathy.",
    "Small retinal abnormalities may be present.",
    "More noticeable retinal abnormalities may be present.",
    "Advanced retinal abnormalities may be present.",
    "The most advanced stage of diabetic retinopathy."
]
