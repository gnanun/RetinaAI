from __future__ import annotations

import os
import uuid
from datetime import datetime, timezone
from html import escape
from io import BytesIO
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from PIL import Image as PILImage


def _reportlab():
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.platypus import (
            Image,
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )
    except ImportError as error:
        raise RuntimeError("ReportLab is required to generate PDF reports.") from error
    return (
        colors,
        A4,
        getSampleStyleSheet,
        inch,
        pdfmetrics,
        TTFont,
        Image,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )


def _escape(value: Any) -> str:
    return escape(str(value), quote=True).replace("\n", "<br/>")


def _image_flowable(value, buffers, max_width, max_height, image_class, paragraph_class, styles):
    if value is None:
        return paragraph_class("Not available", styles["Italic"])
    if isinstance(value, PILImage.Image):
        image_buffer = BytesIO()
        value.convert("RGB").save(image_buffer, format="PNG")
        image_buffer.seek(0)
    elif isinstance(value, bytes):
        image_buffer = BytesIO(value)
    elif hasattr(value, "read"):
        image_buffer = value
        if hasattr(image_buffer, "seek"):
            image_buffer.seek(0)
    else:
        raise ValueError("Report images must be PIL images, bytes, or binary streams.")
    buffers.append(image_buffer)
    flowable = image_class(image_buffer)
    flowable._restrictSize(max_width, max_height)
    return flowable


def _register_unicode_font(pdfmetrics, font_class) -> str:
    candidates = [
        os.environ.get("RETINAAI_REPORT_FONT"),
        r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            try:
                pdfmetrics.registerFont(font_class("RetinaAIUnicode", candidate))
                return "RetinaAIUnicode"
            except (OSError, ValueError):
                continue
    return "Helvetica"


def generate_pdf_report(
    filename: str,
    predicted_grade: str,
    probabilities: Sequence[float],
    classes: Sequence[str],
    *,
    screening_id: str | None = None,
    original_image: PILImage.Image | bytes | None = None,
    enhanced_image: PILImage.Image | bytes | None = None,
    quality: dict[str, Any] | None = None,
    gradcam_image: PILImage.Image | bytes | None = None,
    vessel_image: PILImage.Image | bytes | None = None,
    lesion_summary: str | None = None,
    confidence: float | None = None,
    model_version: str = "unspecified",
    dataset: str = "unspecified",
) -> BytesIO:
    (
        colors,
        page_size,
        get_styles,
        inch,
        pdfmetrics,
        font_class,
        image_class,
        paragraph_class,
        document_class,
        spacer_class,
        table_class,
        table_style_class,
    ) = _reportlab()

    scores = np.asarray(probabilities, dtype=np.float64)
    if len(classes) != 5 or scores.shape != (5,) or not np.isfinite(scores).all():
        raise ValueError("A report requires five finite class probabilities.")
    if np.any(scores < 0) or not np.isclose(scores.sum(), 1.0, atol=1e-3):
        raise ValueError("Class probabilities must be non-negative and sum to 1.")
    if predicted_grade not in classes:
        raise ValueError("Predicted grade must match one of the supplied classes.")
    if confidence is None:
        confidence = float(scores[int(np.argmax(scores))])
    if not 0 <= float(confidence) <= 1:
        raise ValueError("Confidence must be between 0 and 1.")

    report_id = screening_id or uuid.uuid4().hex
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    buffer = BytesIO()
    document = document_class(
        buffer,
        pagesize=page_size,
        rightMargin=42,
        leftMargin=42,
        topMargin=42,
        bottomMargin=42,
        title=f"RetinaAI screening report {report_id}",
    )
    styles = get_styles()
    font_name = _register_unicode_font(pdfmetrics, font_class)
    styles["Normal"].fontName = font_name
    styles["Title"].fontName = font_name
    styles["Heading2"].fontName = font_name
    styles["Italic"].fontName = font_name
    elements = [
        paragraph_class("RetinaAI — Research Screening Report", styles["Title"]),
        spacer_class(1, 10),
        paragraph_class(f"<b>Screening ID:</b> {_escape(report_id)}", styles["Normal"]),
        paragraph_class(f"<b>Date and time:</b> {_escape(generated_at)}", styles["Normal"]),
        paragraph_class(
            f"<b>Image:</b> {_escape(Path(filename.replace(chr(92), '/')).name)}",
            styles["Normal"],
        ),
        paragraph_class(f"<b>Model version:</b> {_escape(model_version)}", styles["Normal"]),
        paragraph_class(f"<b>Evaluation dataset:</b> {_escape(dataset)}", styles["Normal"]),
        spacer_class(1, 10),
        paragraph_class(
            f"<b>Model output:</b> {_escape(predicted_grade)} "
            f"({float(confidence) * 100:.2f}% maximum class probability)",
            styles["Heading2"],
        ),
    ]

    image_buffers = []
    image_data = [
        [
            paragraph_class("<b>Original upload</b>", styles["Normal"]),
            paragraph_class("<b>Enhancement preview</b>", styles["Normal"]),
        ],
        [
            _image_flowable(
                original_image,
                image_buffers,
                3.1 * inch,
                2.0 * inch,
                image_class,
                paragraph_class,
                styles,
            ),
            _image_flowable(
                enhanced_image,
                image_buffers,
                3.1 * inch,
                2.0 * inch,
                image_class,
                paragraph_class,
                styles,
            ),
        ],
    ]
    image_table = table_class(image_data, colWidths=[3.25 * inch, 3.25 * inch])
    image_table.setStyle(
        table_style_class(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.extend([spacer_class(1, 12), image_table, spacer_class(1, 12)])

    quality = quality or {}
    technical_status = quality.get("technical_status")
    if technical_status is None:
        technical_status = "passed" if quality.get("valid") else "not assessed"
    quality_rows = [["Check", "Result", "Score"]]
    for check_name in ("blur", "illumination", "contrast", "field_of_view"):
        check = quality.get("checks", {}).get(check_name)
        if check:
            quality_rows.append(
                [
                    check_name.replace("_", " ").title(),
                    "Passed" if check.get("passed") else "Needs review",
                    str(check.get("score", check.get("coverage", "not recorded"))),
                ]
            )
    quality_table = table_class(
        quality_rows,
        colWidths=[2.0 * inch, 1.8 * inch, 1.7 * inch],
    )
    quality_table.setStyle(
        table_style_class(
            [
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.extend(
        [
            paragraph_class("<b>Image quality checks</b>", styles["Heading2"]),
            paragraph_class(
                f"Technical status: {_escape(technical_status)}. "
                "Clinical gradability and retinal-image origin are not certified by these checks.",
                styles["Normal"],
            ),
            quality_table,
            spacer_class(1, 10),
        ]
    )

    probability_rows = [["DR class", "Probability"]]
    probability_rows.extend(
        [str(class_name), f"{float(score) * 100:.2f}%"]
        for class_name, score in zip(classes, scores)
    )
    probability_table = table_class(probability_rows, colWidths=[3.5 * inch, 2 * inch])
    probability_table.setStyle(
        table_style_class(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#15345b")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    elements.extend(
        [
            paragraph_class("<b>Five-class probability distribution</b>", styles["Heading2"]),
            probability_table,
            spacer_class(1, 12),
        ]
    )

    if gradcam_image is not None:
        elements.extend(
            [
                paragraph_class("<b>Grad-CAM explanation</b>", styles["Heading2"]),
                _image_flowable(
                    gradcam_image,
                    image_buffers,
                    4.5 * inch,
                    3.0 * inch,
                    image_class,
                    paragraph_class,
                    styles,
                ),
                paragraph_class(
                    "Grad-CAM highlights image regions influencing the model output; "
                    "it does not establish that a lesion is present.",
                    styles["Normal"],
                ),
                spacer_class(1, 10),
            ]
        )
    if vessel_image is not None:
        elements.extend(
            [
                paragraph_class("<b>Vessel segmentation</b>", styles["Heading2"]),
                _image_flowable(
                    vessel_image,
                    image_buffers,
                    4.5 * inch,
                    3.0 * inch,
                    image_class,
                    paragraph_class,
                    styles,
                ),
                spacer_class(1, 10),
            ]
        )
    if lesion_summary:
        elements.extend(
            [
                paragraph_class("<b>Lesion analysis</b>", styles["Heading2"]),
                paragraph_class(_escape(lesion_summary), styles["Normal"]),
                spacer_class(1, 10),
            ]
        )
    elements.extend(
        [
            paragraph_class("<b>Interpretation and follow-up</b>", styles["Heading2"]),
            paragraph_class(
                "No automated diagnosis or referral recommendation is generated. "
                "Discuss concerns with a qualified eye-care professional.",
                styles["Normal"],
            ),
            spacer_class(1, 12),
            paragraph_class(
                "Research prototype only. Predictions are not medical diagnoses, "
                "are not independently clinically validated, and must not be used "
                "to make clinical decisions.",
                styles["Italic"],
            ),
        ]
    )
    document.build(elements)
    buffer.seek(0)
    return buffer


def generate_pdf(
    filename: str,
    predicted_grade: str,
    probabilities: Sequence[float],
    classes: Sequence[str],
) -> BytesIO:
    return generate_pdf_report(
        filename,
        predicted_grade,
        probabilities,
        classes,
    )


def generate_professional_report(
    *,
    patient: dict[str, Any] | None = None,
    screening: dict[str, Any] | None = None,
    right_assessment: dict[str, Any] | None = None,
    left_assessment: dict[str, Any] | None = None,
    recommendation: dict[str, Any] | None = None,
    referral: dict[str, Any] | None = None,
    clinician_review: dict[str, Any] | None = None,
) -> BytesIO:
    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_RIGHT
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.platypus import (
            Image,
            PageBreak,
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )
    except ImportError as error:
        raise RuntimeError("ReportLab is required to generate PDF reports.") from error

    patient = patient or {}
    screening = screening or {}
    right_assessment = right_assessment or {}
    left_assessment = left_assessment or {}
    recommendation = recommendation or {}
    referral = referral or {}
    clinician_review = clinician_review or {}

    report_id = screening.get("screening_id") or f"SCR-{uuid.uuid4().hex[:12].upper()}"
    report_number = f"RetinaAI/{report_id}"
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=42,
        rightMargin=42,
        topMargin=46,
        bottomMargin=42,
        title=f"RetinaAI screening report {report_id}",
    )
    font_name = _register_unicode_font(pdfmetrics, TTFont)
    styles = getSampleStyleSheet()
    navy = colors.HexColor("#15345b")
    teal = colors.HexColor("#0ea5a7")
    pale = colors.HexColor("#eef6fb")

    title_style = ParagraphStyle(
        "RetinaAITitle",
        parent=styles["Title"],
        fontName=font_name,
        textColor=navy,
        fontSize=20,
        leading=24,
        spaceAfter=10,
    )
    heading_style = ParagraphStyle(
        "RetinaAIHeading",
        parent=styles["Heading2"],
        fontName=font_name,
        textColor=navy,
        fontSize=13,
        leading=16,
        spaceBefore=8,
        spaceAfter=8,
    )
    normal_style = ParagraphStyle(
        "RetinaAINormal",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=9,
        leading=13,
    )
    small_style = ParagraphStyle(
        "RetinaAISmall",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=7,
        leading=9,
        textColor=colors.HexColor("#526173"),
    )

    def header_footer(canvas, document_instance):
        page_width, page_height = A4
        canvas.saveState()
        canvas.setFillColor(navy)
        canvas.rect(0, page_height - 30, page_width, 30, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont(font_name, 9)
        canvas.drawString(42, page_height - 20, "RetinaAI  |  Diabetic Retinopathy Screening")
        canvas.setStrokeColor(teal)
        canvas.line(42, 34, page_width - 42, 34)
        canvas.setFillColor(colors.HexColor("#526173"))
        canvas.setFont(font_name, 7)
        canvas.drawString(42, 22, f"Report: {report_number}")
        canvas.drawRightString(page_width - 42, 22, f"Page {canvas.getPageNumber()}")
        canvas.restoreState()

    def section_heading(text: str):
        return Paragraph(text, heading_style)

    def kv_table(rows: list[list[Any]], widths=(2.05 * inch, 4.85 * inch)):
        table = Table(
            [[Paragraph(str(key), normal_style), Paragraph(str(value), normal_style)]
             for key, value in rows],
            colWidths=list(widths),
        )
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), pale),
                    ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#1e293b")),
                    ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#cbd5e1")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        return table

    def image_or_unavailable(value, label: str):
        if value is None:
            return Paragraph(f"{label}: Not available", small_style)
        if isinstance(value, PILImage.Image):
            stream = BytesIO()
            value.convert("RGB").save(stream, format="PNG")
            stream.seek(0)
        elif isinstance(value, bytes):
            stream = BytesIO(value)
        else:
            stream = value
        return Image(stream, width=3.05 * inch, height=2.15 * inch)

    elements = []

    # Page 1 - Report summary
    elements.extend([
        Paragraph("SCREENING REPORT", title_style),
        Paragraph("Patient-centered diabetic retinopathy screening summary", normal_style),
        Spacer(1, 12),
        kv_table([
            ("Report number", report_number),
            ("Patient ID", patient.get("patient_id", "Not recorded")),
            ("Patient name", patient.get("full_name", "Not recorded")),
            ("Age and gender", f"{patient.get('age_years') or 'Not recorded'} / {patient.get('gender') or 'Not recorded'}"),
            ("Screening date", screening.get("screening_date", "Not recorded")),
            ("Screening centre", screening.get("screening_centre", "Not recorded")),
            ("Referring provider", screening.get("referring_provider", "Not recorded")),
            ("Overall screening status", screening.get("overall_status", "AI output only")),
        ]),
        Spacer(1, 12),
        section_heading("Key result summary"),
        Paragraph(
            recommendation.get(
                "interpretation",
                "No clinician-reviewed result interpretation was supplied.",
            ),
            normal_style,
        ),
        Spacer(1, 8),
        Paragraph(
            "<b>Important:</b> AI screening output is not a diagnosis. "
            "Clinical findings and treatment require authorized clinician review.",
            normal_style,
        ),
        PageBreak(),
    ])

    # Page 2 - Patient and examination details
    elements.extend([
        section_heading("Patient and Examination Details"),
        kv_table([
            ("Medical history", patient.get("medical_history") or "Not recorded"),
            ("Eye history", patient.get("eye_history") or "Not recorded"),
            ("Diabetes type", patient.get("diabetes_type") or "Not recorded"),
            ("Diabetes duration", patient.get("diabetes_duration") or "Not recorded"),
            ("Examination date", screening.get("screening_date") or "Not recorded"),
            ("Screening centre", screening.get("screening_centre") or "Not recorded"),
            ("Referring provider", screening.get("referring_provider") or "Not recorded"),
            ("Eye examined", screening.get("eye_examined") or "Not recorded"),
            ("Examination notes", screening.get("examination_notes") or "Not recorded"),
            ("Image quality", screening.get("quality_status") or "Not assessed"),
            ("Screening operator", screening.get("screening_operator") or "Not recorded"),
        ]),
        PageBreak(),
    ])

    # Page 3 - Image analysis
    right_original = right_assessment.get("original_image")
    right_enhanced = right_assessment.get("enhanced_image")
    left_original = left_assessment.get("original_image")
    left_enhanced = left_assessment.get("enhanced_image")
    elements.extend([
        section_heading("Retinal Image Analysis"),
        Table(
            [
                [Paragraph("<b>Right eye</b>", normal_style), Paragraph("<b>Left eye</b>", normal_style)],
                [image_or_unavailable(right_original, "Right original"), image_or_unavailable(left_original, "Left original")],
                [image_or_unavailable(right_enhanced, "Right enhanced"), image_or_unavailable(left_enhanced, "Left enhanced")],
            ],
            colWidths=[3.15 * inch, 3.15 * inch],
            style=TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]),
        ),
        Spacer(1, 10),
        kv_table([
            ("Right quality", right_assessment.get("quality_status", "Not assessed")),
            ("Left quality", left_assessment.get("quality_status", "Not assessed")),
            ("Technical observations", screening.get("technical_observations", "Basic technical checks only; clinical gradability not certified.")),
            ("Unavailable analyses", "Lesion and anatomical findings are displayed only when supported by validated model artifacts."),
        ]),
        PageBreak(),
    ])

    # Page 4 - Detailed AI assessment
    def probability_rows(assessment: dict[str, Any]) -> list[list[Any]]:
        rows = [["DR class", "Probability"]]
        probabilities = assessment.get("probabilities")
        classes = assessment.get("classes") or ["No DR", "Mild DR", "Moderate DR", "Severe DR", "Proliferative DR"]
        if probabilities:
            rows.extend([[name, f"{float(value) * 100:.2f}%"] for name, value in zip(classes, probabilities)])
        else:
            rows.extend([[name, "Not assessed"] for name in classes])
        return rows

    right_table = Table(probability_rows(right_assessment), colWidths=[3.45 * inch, 1.45 * inch])
    left_table = Table(probability_rows(left_assessment), colWidths=[3.45 * inch, 1.45 * inch])
    for table in (right_table, left_table):
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), navy),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.45, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))

    elements.extend([
        section_heading("Detailed AI Assessment"),
        Paragraph("<b>Right eye</b>", normal_style),
        Paragraph(
            f"Classification: {right_assessment.get('grade', 'Not assessed')} | "
            f"Confidence: {right_assessment.get('confidence_text', 'Not assessed')}",
            normal_style,
        ),
        right_table,
        Spacer(1, 8),
        Paragraph("<b>Left eye</b>", normal_style),
        Paragraph(
            f"Classification: {left_assessment.get('grade', 'Not assessed')} | "
            f"Confidence: {left_assessment.get('confidence_text', 'Not assessed')}",
            normal_style,
        ),
        left_table,
        Spacer(1, 8),
        Paragraph(
            f"AI model: {screening.get('model_version', 'Not recorded')}",
            normal_style,
        ),
        Paragraph(
            "Validated findings: " + str(right_assessment.get("validated_findings", "Not assessed")),
            normal_style,
        ),
        PageBreak(),
    ])

    # Page 5 - Interpretation
    elements.extend([
        section_heading("Result Interpretation"),
        Paragraph(recommendation.get("interpretation", "Interpretation not generated."), normal_style),
        Spacer(1, 8),
        kv_table([
            ("Screening findings", screening.get("screening_findings", "AI screening output only")),
            ("Severity interpretation", screening.get("severity_interpretation", "Not clinician-confirmed")),
            ("Limitations", "The model cannot replace a clinical examination. Image quality, missing images, and uncertain probabilities can make a result inconclusive."),
            ("Inconclusive status", screening.get("inconclusive_status", "Not applicable or not assessed")),
        ]),
        PageBreak(),
    ])

    # Page 6 - Recommendations and referral
    elements.extend([
        section_heading("Recommendations and Referral"),
        kv_table([
            ("Recommended next action", recommendation.get("action", "Professional review")),
            ("Suggested specialist", recommendation.get("specialist", "Ophthalmologist")),
            ("Referral urgency", recommendation.get("urgency", "Not specified")),
            ("Reason", recommendation.get("reason", "Professional clinical assessment is recommended")),
            ("Follow-up status", recommendation.get("followup_status", "Pending confirmation")),
        ]),
        Spacer(1, 10),
        section_heading("Selected Referral Provider"),
        kv_table([
            ("Provider", referral.get("provider_name") or "No provider selected"),
            ("Specialty", referral.get("provider_specialty") or "Not recorded"),
            ("Clinic or hospital", referral.get("provider_clinic") or "Not recorded"),
            ("Address", referral.get("provider_address") or "Not recorded"),
            ("Contact", referral.get("provider_contact") or "Not recorded"),
            ("Appointment", referral.get("appointment_at") or "Not recorded"),
            ("Referral status", referral.get("referral_status") or "Pending"),
        ]),
        PageBreak(),
    ])

    # Page 7 - Clinician review and closing
    signed = clinician_review.get("approved") is True
    elements.extend([
        section_heading("Clinician Review and Closing"),
        kv_table([
            ("AI findings", screening.get("ai_findings", "AI output only; not clinician-confirmed")),
            ("Clinician-confirmed findings", clinician_review.get("confirmed_findings") or "Not reviewed"),
            ("Clinician diagnosis", clinician_review.get("diagnosis") or "Not issued"),
            ("Treatment plan", clinician_review.get("treatment_plan") or "Not issued"),
            ("Medication", clinician_review.get("medication") or "No clinician prescription recorded"),
            ("Dosage and duration", clinician_review.get("dosage_duration") or "Not applicable"),
            ("Follow-up date", clinician_review.get("followup_date") or "Not recorded"),
            ("Reviewer", clinician_review.get("reviewer_name") or "Not recorded"),
            ("Credentials", clinician_review.get("reviewer_credentials") or "Not recorded"),
            ("Review date", clinician_review.get("review_date") or "Not recorded"),
            ("Report status", "Clinician approved" if signed else "Pending clinician review"),
            ("Signature", clinician_review.get("signature") or "Unsigned / pending approval"),
        ]),
        Spacer(1, 12),
        Paragraph(
            "<b>Medical disclaimer.</b> This report contains research or screening output "
            "and is not a definitive diagnosis or prescription. Only an authorized "
            "clinician may confirm findings or issue treatment.",
            normal_style,
        ),
        Spacer(1, 8),
        Paragraph(
            f"Report ID: {report_id}",
            small_style,
        ),
    ])

    document.build(elements, onFirstPage=header_footer, onLaterPages=header_footer)
    buffer.seek(0)
    return buffer
