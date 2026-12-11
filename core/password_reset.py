
# NetSentinel TwinGuard - Password Reset Service

import secrets
import bcrypt

from datetime import datetime, timedelta, timezone

from database.db import get_connection
from core.email_service import send_otp_email


# Send a password reset code to the registered email
def send_password_reset_otp(email):

    email = email.strip().lower()

    with get_connection() as connection:

        # Find the account using its email
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        # Do not send reset codes to unknown or unverified accounts
        if user is None or not user["is_verified"]:
            return True, "If the verified account exists, a reset code will be sent."

        # Generate a random six-digit code
        otp = str(secrets.randbelow(900000) + 100000)

        # Hash the OTP before storing it
        otp_hash = bcrypt.hashpw(
            otp.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        # Set expiry to five minutes
        expiry = (
            datetime.now(timezone.utc) + timedelta(minutes=5)
        ).isoformat()

        # Save the reset code separately from the verification OTP
        connection.execute(
            """
            UPDATE users
            SET reset_otp_hash = ?, reset_otp_expiry = ?
            WHERE email = ?
            """,
            (otp_hash, expiry, email)
        )

    # Send the reset code using our Gmail service
    success, message = send_otp_email(email, otp)

    if not success:

        # Clear the reset code if email delivery fails
        with get_connection() as connection:
            connection.execute(
                """
                UPDATE users
                SET reset_otp_hash = NULL,
                    reset_otp_expiry = NULL
                WHERE email = ?
                """,
                (email,)
            )

        return False, "Unable to send password reset email."

    return True, "If the verified account exists, a reset code will be sent."


# Verify the reset code
def verify_password_reset_otp(email, entered_otp):

    email = email.strip().lower()

    with get_connection() as connection:

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user is None or not user["is_verified"]:
            return False, "Invalid or expired reset code."

        if not user["reset_otp_hash"] or not user["reset_otp_expiry"]:
            return False, "Invalid or expired reset code."

        # Check the expiration time
        expiry = datetime.fromisoformat(user["reset_otp_expiry"])

        if datetime.now(timezone.utc) > expiry:

            connection.execute(
                """
                UPDATE users
                SET reset_otp_hash = NULL,
                    reset_otp_expiry = NULL
                WHERE email = ?
                """,
                (email,)
            )

            return False, "Reset code expired. Request a new one."

        # Compare entered code with stored hash
        if not bcrypt.checkpw(
            entered_otp.encode("utf-8"),
            user["reset_otp_hash"].encode("utf-8")
        ):
            return False, "Incorrect reset code."

        return True, "Reset code verified successfully."


# Update the password after successful OTP verification
def reset_password(email, entered_otp, new_password):

    email = email.strip().lower()

    # Validate the new password
    if len(new_password) < 8:
        return False, "Password must have at least 8 characters."

    if len(new_password.encode("utf-8")) > 72:
        return False, "Password is too long. Maximum is 72 bytes."

    # Hash the new password
    new_password_hash = bcrypt.hashpw(
        new_password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    with get_connection() as connection:

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user is None or not user["is_verified"]:
            return False, "Invalid or expired reset code."

        if not user["reset_otp_hash"] or not user["reset_otp_expiry"]:
            return False, "Invalid or expired reset code."

        # Check expiry again immediately before changing the password
        expiry = datetime.fromisoformat(user["reset_otp_expiry"])

        if datetime.now(timezone.utc) > expiry:
            connection.execute(
                """
                UPDATE users
                SET reset_otp_hash = NULL,
                    reset_otp_expiry = NULL
                WHERE email = ?
                """,
                (email,)
            )
            return False, "Reset code expired. Request a new one."

        # Confirm that the code is correct
        if not bcrypt.checkpw(
            entered_otp.encode("utf-8"),
            user["reset_otp_hash"].encode("utf-8")
        ):
            return False, "Incorrect reset code."

        # Update password and invalidate the reset code
        connection.execute(
            """
            UPDATE users
            SET password_hash = ?,
                reset_otp_hash = NULL,
                reset_otp_expiry = NULL
            WHERE email = ?
            """,
            (new_password_hash, email)
        )

    return True, "Password changed successfully!"
