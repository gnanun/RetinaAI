import os
import csv
from datetime import datetime

HISTORY_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "prediction_history.csv"
)

def save_prediction(filename, predicted_grade, confidence):
    exists = os.path.exists(HISTORY_FILE)
    with open(HISTORY_FILE, "a", newline="") as file:
        writer = csv.writer(file)
        if not exists:
            writer.writerow(["Date", "Image", "Predicted Grade", "Confidence"])
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            filename,
            predicted_grade,
            round(float(confidence) * 100, 2)
        ])
