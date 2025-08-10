import os
from datetime import datetime
from fpdf import FPDF
from calendar import monthrange
from students import students  # Import your students list

def get_weekday_dates(year, month, weekday):
    """
    Returns all dates in the specified year and month that fall on the given weekday.
    Weekday: 0=Monday, ..., 6=Sunday
    """
    num_days = monthrange(year, month)[1]
    return [
        datetime(year, month, day)
        for day in range(1, num_days + 1)
        if datetime(year, month, day).weekday() == weekday
    ]

def generate_invoice(student_name, month, year, lessons, tax_rate, output_dir):
    subtotal = sum(lesson["fee"] for lesson in lessons)
    total = subtotal

    # Prepare file path
    folder = os.path.join(output_dir, f"{year}-{month:02d}")
    os.makedirs(folder, exist_ok=True)
    filename = f"{student_name.replace(' ', '-').lower()}.pdf"
    filepath = os.path.join(folder, filename)

    # Create PDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=14)
    pdf.cell(0, 10, f"Invoice for {student_name}", ln=True)
    pdf.set_font("Arial", size=11)
    pdf.cell(0, 8, f"Month: {datetime(year, month, 1).strftime('%B %Y')}", ln=True)
    pdf.cell(0, 8, f"Date: {datetime.now().strftime('%Y-%m-%d')}", ln=True)
    pdf.ln(8)

    # Lessons table header
    pdf.set_font("Arial", size=11, style='B')
    pdf.cell(45, 8, "Lesson Date", border=1)
    pdf.cell(28, 8, "Time", border=1)
    pdf.cell(28, 8, "Duration", border=1)
    pdf.cell(35, 8, "Lesson Fee", border=1)
    pdf.ln()
    pdf.set_font("Arial", size=11)

    # Lessons table rows
    for lesson in lessons:
        pdf.cell(45, 8, lesson["date"].strftime('%Y-%m-%d'), border=1)
        pdf.cell(28, 8, lesson["time"], border=1)
        pdf.cell(28, 8, f'{lesson["duration"]} min', border=1)
        pdf.cell(35, 8, f"${lesson['fee']:.2f}", border=1)
        pdf.ln()
    pdf.ln(5)

    # Summary
    pdf.cell(60, 8, "Subtotal:", border=0)
    pdf.cell(60, 8, f"${subtotal:.2f}", border=0, ln=True)
    pdf.cell(60, 8, "Total:", border=0)
    pdf.cell(60, 8, f"${total:.2f}", border=0, ln=True)

    # Save PDF
    pdf.output(filepath)
    print(f"Invoice saved: {filepath}")

if __name__ == "__main__":
    # Set your billing period and tax rate here
    print("Script started")
    month = 8
    year = 2025
    tax_rate = 0.08  # 8% tax
    output_dir = "invoices"

    for student in students:
        lessons = []
        for sched in student["schedule"]:
            # Find all dates in the month for this weekday
            dates = get_weekday_dates(year, month, sched["weekday"])
            for date in dates:
                lessons.append({
                    "date": date,
                    "time": sched["time"],
                    "duration": sched["duration"],
                    "fee": sched["duration"] * sched["rate_per_minute"]
                })
        if lessons:
            generate_invoice(student["name"], month, year, lessons, tax_rate, output_dir)