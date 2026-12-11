
# NetSentinel TwinGuard - Modern Sign Up Screen

import re

from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QCheckBox,
    QMessageBox, QFrame
)

from PySide6.QtCore import Qt

from gui.pages.otp_verify import OTPVerificationWindow
from modules.auth import register_user


class SignupWindow(QWidget):

    def __init__(self, login_window=None):
        super().__init__()

        self.login_window = login_window
        self.otp_window = None

        # Window settings
        self.setWindowTitle("NetSentinel TwinGuard - Sign Up")
        self.resize(1000, 720)
        self.setMinimumSize(850, 650)

        # Main layout
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # LEFT WELCOME PANEL
        left_panel = QFrame()
        left_panel.setObjectName("leftPanel")

        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(45, 50, 45, 50)

        logo = QLabel("NETSENTINEL")
        logo.setObjectName("logo")

        welcome = QLabel("Secure Your\nDigital World.")
        welcome.setObjectName("welcome")
        welcome.setWordWrap(True)

        description = QLabel(
            "Create your account and access the\n"
            "TwinGuard LAN security platform."
        )
        description.setObjectName("description")

        security_label = QLabel("●  SECURE ACCOUNT REGISTRATION")
        security_label.setObjectName("securityLabel")

        left_layout.addStretch()
        left_layout.addWidget(logo)
        left_layout.addSpacing(40)
        left_layout.addWidget(welcome)
        left_layout.addSpacing(18)
        left_layout.addWidget(description)
        left_layout.addSpacing(35)
        left_layout.addWidget(security_label)
        left_layout.addStretch()

        left_panel.setLayout(left_layout)

        # RIGHT REGISTRATION PANEL
        right_panel = QWidget()
        right_panel.setObjectName("rightPanel")

        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(65, 35, 65, 35)
        right_layout.setSpacing(12)

        heading = QLabel("Create Account")
        heading.setObjectName("heading")

        subtitle = QLabel("Enter your details to get started.")
        subtitle.setObjectName("subtitle")

        # Username
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Choose a username")
        self.username_input.setMaxLength(40)

        # Email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email address")
        self.email_input.textChanged.connect(self.validate_email)

        self.email_status = QLabel("We'll send a verification code to this address.")
        self.email_status.setObjectName("hint")

        # Password
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Create a password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.textChanged.connect(self.check_password_strength)

        # Password strength indicator
        self.strength_label = QLabel("Password strength: Not entered")
        self.strength_label.setObjectName("hint")

        # Confirm password
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Confirm password")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.textChanged.connect(
            self.check_password_match
        )

        self.match_label = QLabel("")
        self.match_label.setObjectName("hint")

        # Show password checkbox
        self.show_password = QCheckBox("Show passwords")
        self.show_password.toggled.connect(self.toggle_password)

        # Buttons
        self.signup_button = QPushButton("CREATE ACCOUNT  →")
        self.signup_button.setObjectName("mainButton")
        self.signup_button.clicked.connect(self.handle_signup)

        self.back_button = QPushButton("← BACK TO SIGN IN")
        self.back_button.setObjectName("secondaryButton")
        self.back_button.clicked.connect(self.go_to_login)

        # Form layout
        right_layout.addStretch()
        right_layout.addWidget(heading)
        right_layout.addWidget(subtitle)
        right_layout.addSpacing(18)

        right_layout.addWidget(self.username_input)
        right_layout.addWidget(self.email_input)
        right_layout.addWidget(self.email_status)
        right_layout.addWidget(self.password_input)
        right_layout.addWidget(self.strength_label)
        right_layout.addWidget(self.confirm_password_input)
        right_layout.addWidget(self.match_label)
        right_layout.addWidget(self.show_password)

        right_layout.addSpacing(12)
        right_layout.addWidget(self.signup_button)
        right_layout.addWidget(self.back_button)
        right_layout.addStretch()

        right_panel.setLayout(right_layout)

        # Combine both panels
        main_layout.addWidget(left_panel, 1)
        main_layout.addWidget(right_panel, 1)

        self.setLayout(main_layout)

        # Application styling
        self.setStyleSheet("""
            QWidget {
                background-color: #101820;
                color: white;
                font-family: Arial;
                font-size: 14px;
            }

            QFrame#leftPanel {
                background-color: #142936;
                border-right: 2px solid #20c997;
            }

            QLabel#logo {
                color: #20c997;
                font-size: 24px;
                font-weight: bold;
            }

            QLabel#welcome {
                color: white;
                font-size: 39px;
                font-weight: bold;
            }

            QLabel#description {
                color: #a9bac5;
                font-size: 15px;
            }

            QLabel#securityLabel {
                color: #20c997;
                font-size: 11px;
                font-weight: bold;
            }

            QLabel#heading {
                color: #20c997;
                font-size: 30px;
                font-weight: bold;
            }

            QLabel#subtitle {
                color: #a9bac5;
                font-size: 13px;
            }

            QLabel#hint {
                color: #8498a5;
                font-size: 11px;
            }

            QLineEdit {
                background-color: #1c2b36;
                border: 1px solid #344955;
                border-radius: 8px;
                padding: 13px;
                color: white;
                font-size: 14px;
            }

            QLineEdit:focus {
                border: 2px solid #20c997;
                background-color: #203441;
            }

            QCheckBox {
                color: #a9bac5;
                spacing: 8px;
            }

            QPushButton {
                border-radius: 8px;
                padding: 14px;
                font-weight: bold;
            }

            QPushButton#mainButton {
                background-color: #20c997;
                color: #101820;
            }

            QPushButton#mainButton:hover {
                background-color: #17a589;
            }

            QPushButton#mainButton:disabled {
                background-color: #52646b;
                color: #a9bac5;
            }

            QPushButton#secondaryButton {
                background-color: #263c49;
                color: #20c997;
                border: 1px solid #20c997;
            }

            QPushButton#secondaryButton:hover {
                background-color: #344955;
            }
        """)

    # Show or hide both password fields
    def toggle_password(self, checked):

        mode = QLineEdit.Normal if checked else QLineEdit.Password

        self.password_input.setEchoMode(mode)
        self.confirm_password_input.setEchoMode(mode)

    # Check email format while typing
    def validate_email(self, email):

        if not email:
            self.email_status.setText(
                "We'll send a verification code to this address."
            )
            self.email_status.setStyleSheet("color: #8498a5;")
            return

        valid = re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email.strip()
        )

        if valid:
            self.email_status.setText("✓ Email format looks valid")
            self.email_status.setStyleSheet("color: #20c997;")
        else:
            self.email_status.setText("Please enter a valid email address")
            self.email_status.setStyleSheet("color: #ff7777;")

    # Display password strength
    def check_password_strength(self, password):

        score = 0

        if len(password) >= 8:
            score += 1

        if re.search(r"[A-Z]", password):
            score += 1

        if re.search(r"[a-z]", password):
            score += 1

        if re.search(r"[0-9]", password):
            score += 1

        if re.search(r"[^A-Za-z0-9]", password):
            score += 1

        labels = {
            0: ("Not entered", "#8498a5"),
            1: ("Very weak", "#ff7777"),
            2: ("Weak", "#ff9f43"),
            3: ("Fair", "#e5c453"),
            4: ("Strong", "#20c997"),
            5: ("Very strong", "#20c997")
        }

        text, color = labels[score]

        self.strength_label.setText(
            f"Password strength: {text}"
        )
        self.strength_label.setStyleSheet(
            f"color: {color}; font-size: 11px;"
        )

    # Check whether passwords match
    def check_password_match(self):

        password = self.password_input.text()
        confirm = self.confirm_password_input.text()

        if not confirm:
            self.match_label.setText("")
        elif password == confirm:
            self.match_label.setText("✓ Passwords match")
            self.match_label.setStyleSheet("color: #20c997;")
        else:
            self.match_label.setText("✗ Passwords do not match")
            self.match_label.setStyleSheet("color: #ff7777;")

    # Register user and send OTP
    def handle_signup(self):

        username = self.username_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text()
        confirm = self.confirm_password_input.text()

        if not all([username, email, password, confirm]):
            QMessageBox.warning(
                self, "Missing Information",
                "Please complete all fields."
            )
            return

        if password != confirm:
            QMessageBox.warning(
                self, "Password Mismatch",
                "Your passwords do not match."
            )
            return

        if len(password) < 8:
            QMessageBox.warning(
                self, "Weak Password",
                "Your password must have at least 8 characters."
            )
            return

        if len(password.encode("utf-8")) > 72:
            QMessageBox.warning(
                self, "Password Too Long",
                "Password must not exceed 72 UTF-8 bytes."
            )
            return

        # Prevent repeated clicks while sending the OTP
        self.signup_button.setEnabled(False)
        self.signup_button.setText("SENDING CODE...")

        try:
            success, message = register_user(
                username, email, password
            )
        finally:
            self.signup_button.setEnabled(True)
            self.signup_button.setText("CREATE ACCOUNT  →")

        if success:

            QMessageBox.information(
                self, "Account Created", message
            )

            self.otp_window = OTPVerificationWindow(
                email, self
            )

            self.hide()
            self.otp_window.show()

        else:
            QMessageBox.warning(
                self, "Registration Failed", message
            )

    # Return to login
    def go_to_login(self):

        self.close()

        if self.login_window:
            self.login_window.show()
