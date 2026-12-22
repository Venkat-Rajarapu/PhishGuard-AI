import csv
import io

from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_pdf_report(scan):

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#1d4ed8"),
        alignment=TA_CENTER,
        spaceAfter=10
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#1e3a8a"),
        spaceBefore=12,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    elements = []

    elements.append(
        Paragraph("PHISHGUARD AI", title_style)
    )

    elements.append(
        Paragraph(
            "AI-Based Phishing Website Detection Report",
            ParagraphStyle(
                "Subtitle",
                parent=normal_style,
                alignment=TA_CENTER
            )
        )
    )

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph("Scan Information", heading_style)
    )

    scan_data = [
        ["Scan ID", str(scan["id"])],
        ["Website URL", str(scan["url"])],
        ["Scan Date", str(scan["created_at"])],
        ["Classification", str(scan["classification"])],
        ["Risk Level", str(scan["risk_level"])],
        ["Prediction Model", str(scan["model_name"])]
    ]

    table = Table(
        scan_data,
        colWidths=[45 * mm, 115 * mm]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1),
             colors.HexColor("#dbeafe")),

            ("TEXTCOLOR", (0, 0), (0, -1),
             colors.HexColor("#1e3a8a")),

            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#cbd5e1")),

            ("PADDING", (0, 0), (-1, -1), 9),

            ("VALIGN", (0, 0), (-1, -1), "TOP")
        ])
    )

    elements.append(table)

    elements.append(
        Paragraph("Prediction Analysis", heading_style)
    )

    prediction_data = [
        ["Metric", "Result"],
        [
            "Phishing Score",
            f"{scan['phishing_probability']}%"
        ],
        [
            "Legitimate Score",
            f"{scan['legitimate_probability']}%"
        ]
    ]

    prediction_table = Table(
        prediction_data,
        colWidths=[80 * mm, 80 * mm]
    )

    prediction_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#1e3a8a")),

            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.white),

            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#cbd5e1")),

            ("PADDING", (0, 0), (-1, -1), 9)
        ])
    )

    elements.append(prediction_table)

    elements.append(
        Paragraph("Analysis Explanation", heading_style)
    )

    explanation = escape(
        str(scan.get("explanation") or "No explanation available.")
    )

    elements.append(
        Paragraph(explanation, normal_style)
    )

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph("Important Disclaimer", heading_style)
    )

    disclaimer = (
        "This report contains an experimental prediction generated "
        "using an XGBoost URL-only machine learning model. The model "
        "uses eight URL-derived features. Its scores are not calibrated "
        "probabilities and do not guarantee that a website is safe "
        "or malicious. Independent verification is recommended."
    )

    elements.append(
        Paragraph(disclaimer, normal_style)
    )

    document.build(elements)

    buffer.seek(0)

    return buffer.getvalue()


def generate_csv_report(scans):

    output = io.StringIO()

    fieldnames = [
        "id",
        "url",
        "classification",
        "prediction",
        "phishing_probability",
        "legitimate_probability",
        "risk_level",
        "model_name",
        "explanation",
        "created_at"
    ]

    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames,
        extrasaction="ignore"
    )

    writer.writeheader()

    for scan in scans:
        writer.writerow(dict(scan))

    return output.getvalue().encode("utf-8-sig")