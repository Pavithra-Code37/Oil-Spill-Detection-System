
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def generate_report(report_data, output_dir="reports"):

    os.makedirs(output_dir, exist_ok=True)

    filename = (
        "oil_spill_report_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".pdf"
    )

    file_path = os.path.join(output_dir, filename)

    pdf = canvas.Canvas(file_path, pagesize=A4)

    width, height = A4
    y = height - 60

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "Oil Spill Detection System")

    y -= 40
    pdf.setFont("Helvetica", 11)

    pdf.drawString(
        50, y,
        "Report Date: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    y -= 35

    for key, value in report_data.items():

        if y < 60:
            pdf.showPage()
            y = height - 60
            pdf.setFont("Helvetica", 11)

        pdf.drawString(50, y, f"{key}: {str(value)[:100]}")
        y -= 25

    y -= 15

    pdf.drawString(
        50, y,
        "Note: These are potential candidates, not confirmed oil spills."
    )

    pdf.save()

    return file_path
