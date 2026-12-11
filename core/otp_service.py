
# NetSentinel TwinGuard - OTP Verification Service

import secrets
import bcrypt

from datetime import datetime, timedelta, timezone

from database.db import get_connection
from core.email_service import send_otp_email


# Generate and email a verification code
def send_verification_otp(email):

    email = email.strip().lower()

    # Find the account using its email address
    with get_connection() as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user is None:
            return False, "No account found with this email."

        if user["is_verified"]:
            return False, "This email is already verified."

        # Generate a random six-digit code
        otp = str(secrets.randbelow(900000) + 100000)

        # Hash the code before storing it
        otp_hash = bcrypt.hashpw(
            otp.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        # Set the expiry time to five minutes from now
        expiry = (
            datetime.now(timezone.utc) + timedelta(minutes=5)
        ).isoformat()

        connection.execute(
            """
            UPDATE users
            SET otp_hash = ?, otp_expiry = ?
            WHERE email = ?
            """,
            (otp_hash, expiry, email)
        )

    # Send the code to the user's email
    success, message = send_otp_email(email, otp)

    if not success:
        # Remove the code if email delivery failed
        with get_connection() as connection:
            connection.execute(
                """
                UPDATE users
                SET otp_hash = NULL, otp_expiry = NULL
                WHERE email = ?
                """,
                (email,)
            )

        return False, message

    return True, "Verification code sent to your email."


# Verify the code entered by the user
def verify_email_otp(email, entered_otp):

    email = email.strip().lower()

    # Find the account
    with get_connection() as connection:

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user is None:
            return False, "Account not found."

        if user["is_verified"]:
            return False, "This email is already verified."

        if not user["otp_hash"] or not user["otp_expiry"]:
            return False, "Please request a new verification code."

        # Check whether the code has expired
        expiry = datetime.fromisoformat(user["otp_expiry"])

        if datetime.now(timezone.utc) > expiry:
            connection.execute(
                """
                UPDATE users
                SET otp_hash = NULL, otp_expiry = NULL
                WHERE email = ?
                """,
                (email,)
            )

            return False, "Verification code expired. Request a new one."

        # Compare the entered code with the stored hash
        if not bcrypt.checkpw(
            entered_otp.encode("utf-8"),
            user["otp_hash"].encode("utf-8")
        ):
            return False, "Incorrect verification code."

        # Activate the account and remove the used code
        connection.execute(
            """
            UPDATE users
            SET is_verified = 1,
                otp_hash = NULL,
                otp_expiry = NULL
            WHERE email = ?
            """,
            (email,)
        )

        return True, "Email verified successfully!"
