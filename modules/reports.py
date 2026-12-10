
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm


def generate_report(report_data, output_dir="reports"):
    os.makedirs(output_dir, exist_ok=True)

    filename = (
        "oil_spill_report_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".pdf"
    )

    file_path = os.path.join(output_dir, filename)

    document = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()
    content = []

    content.append(
        Paragraph("Oil Spill Detection & Monitoring System",
                  styles["Title"])
    )
    content.append(Spacer(1, 12))

    content.append(
        Paragraph("Analysis Report", styles["Heading2"])
    )
    content.append(Spacer(1, 10))

    rows = [["Parameter", "Analysis Result"]]

    for key, value in report_data.items():
        rows.append([str(key), str(value)])

    table = Table(rows, colWidths=[65 * mm, 95 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    content.append(table)
    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            "<b>Important Note:</b> This system identifies potential "
            "oil spill candidates only. Results require further "
            "verification and do not confirm an actual oil spill.",
            styles["BodyText"]
        )
    )

    document.build(content)

    return file_path
