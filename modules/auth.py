
# NetSentinel TwinGuard - Authentication System

import re
import sqlite3
import bcrypt

from database.db import get_connection
from core.otp_service import send_verification_otp


# Register a new user and send an email verification code
def register_user(username, email, password):

    username = username.strip()
    email = email.strip().lower()

    # Validate username
    if len(username) < 3:
        return False, "Username must have at least 3 characters."

    # Validate email format
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Please enter a valid email address."

    # Validate password
    if len(password) < 8:
        return False, "Password must have at least 8 characters."

    if len(password.encode("utf-8")) > 72:
        return False, "Password is too long. Maximum is 72 bytes."

    # Securely hash the password
    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    try:
        # Create an unverified account
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO users
                (username, email, password_hash, is_verified)
                VALUES (?, ?, ?, 0)
                """,
                (username, email, password_hash)
            )

    except sqlite3.IntegrityError:
        return False, "Username or email already exists."

    # Send verification code to the registered email
    success, message = send_verification_otp(email)

    if not success:
        return False, (
            "Account saved, but email verification could not be sent. "
            + message
        )

    return True, "Account created! Check your email for the verification code."


# Log in an existing user
def login_user(username, password):

    with get_connection() as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE username = ?",
            (username.strip(),)
        ).fetchone()

    if user is None:
        return False, "Invalid username or password."

    # Check whether the email has been verified
    if not user["is_verified"]:
        return False, "Please verify your email before logging in."

    # Check the password against its stored hash
    stored_hash = user["password_hash"].encode("utf-8")

    if bcrypt.checkpw(password.encode("utf-8"), stored_hash):

        # Return only safe account information
        safe_user = {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "created_at": user["created_at"]
        }

        return True, safe_user

    return False, "Invalid username or password."
