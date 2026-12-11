
# NetSentinel TwinGuard - Gmail Email Service

import os
import smtplib
import ssl

from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv


# Find the main project folder and load its .env file
PROJECT_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_DIR / ".env"

load_dotenv(ENV_FILE)


def send_otp_email(receiver_email, otp):

    # Read Gmail credentials from the .env file
    sender_email = os.getenv("GMAIL_ADDRESS")
    app_password = os.getenv("GMAIL_APP_PASSWORD")

    # Make sure credentials are configured
    if not sender_email or not app_password:
        return False, "Gmail credentials are missing from .env"

    # Create the email message
    message = EmailMessage()
    message["Subject"] = "NetSentinel TwinGuard - Email Verification"
    message["From"] = sender_email
    message["To"] = receiver_email

    message.set_content(f"""
Hello,

Your NetSentinel TwinGuard verification code is:

{otp}

This code is valid for 5 minutes.

If you did not request this code, please ignore this email.

NetSentinel TwinGuard Security Team
""")

    try:
        # Connect securely to Gmail SMTP
        context = ssl.create_default_context()

        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465,
            context=context,
            timeout=20
        ) as server:

            # Log in to Gmail
            server.login(sender_email, app_password)

            # Send the email
            server.send_message(message)

        return True, "Verification email sent successfully!"

    except Exception as error:
        # Return an error if email delivery fails
        return False, f"Email sending failed: {error}"
