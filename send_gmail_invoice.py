import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from email.mime.text import MIMEText
import os
from students import students
from dotenv import load_dotenv
from datetime import datetime

# Load .env file
load_dotenv()

GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

env_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path=env_path)

# Debugging
print(f"Loaded .env from: {env_path}")
print(f"GMAIL_USER: {os.getenv('GMAIL_USER')}")

# Dynamically construct the PDF path
current_date = datetime.now()
year_month = current_date.strftime("%Y-%m")  # Format as YYYY-MM
invoice_directory = os.path.join("invoices", year_month)

# Extract the billed month
billed_month = current_date.strftime("%B")  # Example: "August"

# Check if the PDF exists before sending
def send_invoice_email_gmail(payer_email, cc_emails, payer_firstname, student_name, pdf_filename, gmail_user, gmail_app_password, invoice_directory):
    pdf_path = os.path.join(invoice_directory, pdf_filename)

    if not os.path.exists(pdf_path):
        print(f"Invoice PDF not found for {student_name} at {pdf_path}")
        return

    subject = f"Piano Lesson in {billed_month}"
    body = f"""Dear {payer_firstname},

Please see the attached invoice for {billed_month}. You may pay via Apple Pay(786-879-9951), Venmo(@jessepianist), Zelle(786-879-9951), or by cash/check in person. Please let me know if you have any questions.

Thank you,

Jesse Cunningham
(786)879-9951
cupiano.com
"""

    # Create the email
    message = MIMEMultipart()
    message["From"] = gmail_user
    message["To"] = payer_email
    message["CC"] = ", ".join(cc_emails)  # CC recipients
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))

    # Attach the PDF
    with open(pdf_path, "rb") as f:
        attach = MIMEApplication(f.read(), _subtype="pdf")
        attach.add_header("Content-Disposition", "attachment", filename=os.path.basename(pdf_path))
        message.attach(attach)

    # Send via Gmail's SMTP server
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(gmail_user, gmail_app_password)
            server.sendmail(gmail_user, [payer_email] + cc_emails, message.as_string())
        print(f"Sent invoice for {student_name} to {payer_email} (CC: {', '.join(cc_emails)})")
    except Exception as e:
        print(f"Failed to send invoice for {student_name} to {payer_email}: {e}")

# Example usage
for student in students:
    payer_email = student["payer_email"]
    cc_emails = student.get("cc_emails", [])  # Get CC emails or default to an empty list
    payer_firstname = student.get("payer_firstname", student.get("payer_name"))
    student_name = student["name"]

    # Ensure cc_emails is always a list
    if isinstance(cc_emails, str):  # If it's a single email as a string
        cc_emails = [cc_emails]  # Convert it to a list
   
     # Generate a combined PDF filename for the payer
    pdf_filename = f"{payer_firstname.lower()}_invoice.pdf"
    pdf_path = os.path.join(invoice_directory, pdf_filename)

    # Check if the file exists
    if not os.path.exists(pdf_path):
        print(f"Invoice PDF not found for {payer_firstname} at {pdf_path}")
        continue  # Skip to the next payer if the file is missing

    print(f"Found PDF for {payer_firstname} at {pdf_path}")
    
    send_invoice_email_gmail(
        payer_email,
        cc_emails,
        payer_firstname,
        student_name,
        pdf_filename,
        GMAIL_USER,
        GMAIL_APP_PASSWORD,
        invoice_directory  # Pass the dynamically constructed directory
    )