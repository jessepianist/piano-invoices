import os
from datetime import datetime
from fpdf import FPDF
from calendar import monthrange
from students import students 

def generate_invoice_for_two_months(student, lessons_by_month, output_path, months):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    # Current date at the top right
    today_str = datetime.today().strftime("Date: %Y-%m-%d")
    pdf.cell(0, 10, today_str, ln=True, align="R")

    # Invoice for student, left-aligned
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, f"Invoice for {student['name']}", ln=True, align="L")
    pdf.ln(5)

    grand_total = 0

    for year, month in months:
        month_name = datetime(year, month, 1).strftime("%B %Y")
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 10, month_name, ln=True)
        pdf.set_font("Arial", size=12)
        pdf.cell(40, 8, "Date", 1)
        pdf.cell(30, 8, "Time", 1)
        pdf.cell(30, 8, "Duration", 1)
        pdf.cell(30, 8, "Charge", 1)
        pdf.ln()
        
        subtotal = 0
        lessons = lessons_by_month.get((year, month), [])
        for lesson in lessons:
            date_str = lesson['date'].strftime("%m/%d/%Y")
            pdf.cell(40, 8, date_str, 1)
            pdf.cell(30, 8, lesson['time'], 1)
            pdf.cell(30, 8, f"{lesson['duration']} min", 1)
            pdf.cell(30, 8, f"${lesson['charge']:.2f}", 1)
            pdf.ln()
            subtotal += lesson['charge']
        pdf.cell(100, 8, "Subtotal:", 1)
        pdf.cell(30, 8, f"${subtotal:.2f}", 1)
        pdf.ln(15)
        grand_total += subtotal

    # Grand total (no tax)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(100, 10, "Grand Total:", 1)
    pdf.cell(30, 10, f"${grand_total:.2f}", 1)
    pdf.ln()

    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.output(output_path)