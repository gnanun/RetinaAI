from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from io import BytesIO
from datetime import datetime

def generate_pdf(filename, predicted_grade, probabilities, classes):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=45, leftMargin=45,
        topMargin=45, bottomMargin=45
    )
    styles = getSampleStyleSheet()
    elements = [
        Paragraph("<b>RetinaAI - Prediction Report</b>", styles["Title"]),
        Spacer(1, 20),
        Paragraph(
            "Report Date: " + datetime.now().strftime("%d-%m-%Y %H:%M"),
            styles["Normal"]
        ),
        Paragraph("Image Name: " + str(filename), styles["Normal"]),
        Spacer(1, 20),
        Paragraph("<b>Predicted Grade: " + str(predicted_grade) + "</b>",
                  styles["Heading2"])
    ]
    data = [["DR Classification", "Probability"]]
    for name, probability in zip(classes, probabilities):
        data.append([name, f"{float(probability) * 100:.2f}%"])
    table = Table(data, colWidths=[3.5 * inch, 2 * inch])
    table.setStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#15345b")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("PADDING", (0,0), (-1,-1), 9)
    ])
    elements.extend([
        Spacer(1, 20), table, Spacer(1, 25),
        Paragraph(
            "Disclaimer: Experimental AI prediction for academic research. "
            "Not a medical diagnosis or a basis for clinical decisions.",
            styles["Normal"]
        )
    ])
    doc.build(elements)
    buffer.seek(0)
    return buffer
