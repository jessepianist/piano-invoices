import os
from datetime import datetime, timedelta
from fpdf import FPDF
from calendar import monthrange
from collections import defaultdict
from students import students  # Import your students list

def get_last_n_days(year, month, target_weekday, n):
    """Find the last n specific weekdays of a given month."""
    last_day = datetime(year, month + 1, 1) - timedelta(days=1)  # Last day of the month
    target_days = []
    for i in range(last_day.day, 0, -1):
        date = datetime(year, month, i)
        if date.weekday() == target_weekday:  # Match the target weekday
            target_days.append(date)
            if len(target_days) == n:
                break
    return target_days[::-1]  # Return in ascending order

def calculate_lessons(student, target_days, target_weekday):
    """Calculate lessons for a student on specific weekdays."""
    lessons = []
    for lesson in student["schedule"]:
        if lesson["weekday"] == target_weekday:  # Match the target weekday
            for day in target_days:
                charge = lesson["duration"] * lesson["rate_per_minute"]
                lessons.append({
                    "student_name": student["name"],  # Include the student's name
                    "date": day,
                    "time": lesson["time"],
                    "duration": lesson["duration"],
                    "charge": charge,
                })
    return lessons

def generate_invoice(payer_name, lessons, output_path, month, year):
    """Generate a PDF invoice for a payer."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    # Title and payer info
    pdf.cell(0, 10, f"Invoice for {payer_name}", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", "B", 12)
    month_name = f"{month:02d}/{year}"
    pdf.cell(0, 10, f"Month: {month_name}", ln=True)
    pdf.set_font("Arial", size=12)
    pdf.cell(50, 8, "Student", 1)
    pdf.cell(30, 8, "Date", 1)
    pdf.cell(30, 8, "Time", 1)
    pdf.cell(30, 8, "Duration", 1)
    pdf.cell(30, 8, "Charge", 1)
    pdf.ln()

    subtotal = 0
    for lesson in lessons:
        date_str = lesson['date'].strftime("%m/%d/%Y")
        pdf.cell(50, 8, lesson['student_name'], 1)
        pdf.cell(30, 8, date_str, 1)
        pdf.cell(30, 8, lesson['time'], 1)
        pdf.cell(30, 8, f"{lesson['duration']} min", 1)
        pdf.cell(30, 8, f"${lesson['charge']:.2f}", 1)
        pdf.ln()
        subtotal += lesson['charge']

    pdf.cell(140, 8, "Total:", 1)
    pdf.cell(30, 8, f"${subtotal:.2f}", 1)
    pdf.ln()

    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.output(output_path)

# Interactive input
year = int(input("Enter the year (e.g., 2025): "))
month = int(input("Enter the month (e.g., 8 for August): "))
num_days = int(input("How many days do you want to bill (descending order)? "))
weekdays = input("Enter the weekdays you want to bill (e.g., 3,6 for Thursday and Sunday): ")
weekdays = [int(day.strip()) for day in weekdays.split(",")]

# Group students by payer_email
grouped_students = defaultdict(list)
for student in students:
    grouped_students[student["payer_email"]].append(student)

# Generate invoices for each payer
output_dir = "invoices"
for payer_email, student_list in grouped_students.items():
    payer_name = student_list[0]["payer_name"]  # Use the payer's name from the first student
    all_lessons = []

    for student in student_list:
        for weekday in weekdays:
            target_days = get_last_n_days(year, month, weekday, num_days)
            lessons = calculate_lessons(student, target_days, weekday)
            all_lessons.extend(lessons)

    if all_lessons:
        # Generate the invoice PDF
        output_path = os.path.join(output_dir, f"{year}-{month:02d}", f"{payer_name.replace(' ', '_').lower()}_invoice.pdf")
        generate_invoice(payer_name, all_lessons, output_path, month, year)