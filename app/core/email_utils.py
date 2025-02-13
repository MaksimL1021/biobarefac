# app/core/email_utils.py
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pydantic import EmailStr
from ..core.config import settings

def send_verification_email(email: EmailStr, code: str):
    msg = MIMEMultipart()
    msg['From'] = settings.mail_username
    msg['To'] = email
    msg['Subject'] = "Email Verification"

    body = f"Your verification code is {code}"
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(settings.mail_username, settings.mail_password)
        text = msg.as_string()
        server.sendmail(settings.mail_username, email, text)
        server.quit()
        print("Email sent successfully")
    except Exception as e:
        print(f"Failed to send email: {e}")