"""
Generates a sample invoice PDF for testing the HTML email script.
Run this once: python create_sample_pdf.py
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm

def create_invoice(filename: str, data: dict) -> None:
    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # ── Title ─────────────────────────────────────────────────
    elements.append(Paragraph(f"INVOICE #{data['invoice_id']}", styles["Title"]))
    elements.append(Spacer(1, 0.5 * cm))

    # ── Customer Info ─────────────────────────────────────────
    elements.append(Paragraph(f"Bill To: <b>{data['name']}</b>", styles["Normal"]))
    elements.append(Paragraph(f"Date: {data['date']}", styles["Normal"]))
    elements.append(Spacer(1, 0.5 * cm))

    # ── Items Table ───────────────────────────────────────────
    table_data = [
        ["Item", "Qty", "Unit Price", "Total"],
        ["Python Course", "1", "$49.00", "$49.00"],
        ["Email Automation Module", "1", "$19.00", "$19.00"],
        ["", "", "Subtotal", f"${data['amount']}"],
        ["", "", "Tax (10%)", f"${round(data['amount'] * 0.10, 2)}"],
        ["", "", "Total Due", f"${round(data['amount'] * 1.10, 2)}"],
    ]

    table = Table(table_data, colWidths=[8 * cm, 2 * cm, 4 * cm, 4 * cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4A90D9")),
        ("TEXTCOLOR",  (0, 0), (-1, 0), colors.white),
        ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN",      (1, 0), (-1, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("GRID",       (0, 0), (-1, -2), 0.5, colors.grey),
        ("FONTNAME",   (2, -3), (-1, -1), "Helvetica-Bold"),
        ("LINEABOVE",  (2, -3), (-1, -3), 1, colors.black),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 1 * cm))
    elements.append(Paragraph("Thank you for your business!", styles["Normal"]))

    doc.build(elements)
    print(f"[OK] PDF created: {filename}")


if __name__ == "__main__":
    create_invoice(
        filename="invoice_sample.pdf",
        data={
            "invoice_id": "INV-001",
            "name": "John Doe",
            "date": "2026-08-10",
            "amount": 68.00,
        }
    )
