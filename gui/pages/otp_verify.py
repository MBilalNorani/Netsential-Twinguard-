
# NetSentinel TwinGuard - Email OTP Verification Screen

from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QMessageBox
)

from PySide6.QtCore import Qt

from core.otp_service import (
    verify_email_otp,
    send_verification_otp
)


class OTPVerificationWindow(QWidget):

    def __init__(self, email, signup_window=None):
        super().__init__()

        # Store the email being verified
        self.email = email
        self.signup_window = signup_window

        # Window settings
        self.setWindowTitle("NetSentinel - Email Verification")
        self.setFixedSize(480, 430)

        # Main layout
        layout = QVBoxLayout()
        layout.setContentsMargins(45, 40, 45, 40)
        layout.setSpacing(15)

        # Heading
        heading = QLabel("VERIFY YOUR EMAIL")
        heading.setAlignment(Qt.AlignCenter)
        heading.setStyleSheet(
            "font-size: 25px; font-weight: bold; color: #20c997;"
        )

        # Instructions
        instructions = QLabel(
            f"A verification code has been sent to:\n{self.email}"
        )
        instructions.setAlignment(Qt.AlignCenter)
        instructions.setWordWrap(True)

        # OTP input
        self.otp_input = QLineEdit()
        self.otp_input.setPlaceholderText("Enter 6-digit OTP")
        self.otp_input.setMaxLength(6)
        self.otp_input.setAlignment(Qt.AlignCenter)
        self.otp_input.setStyleSheet(
            "font-size: 22px; letter-spacing: 6px; padding: 14px;"
        )

        # Verify button
        self.verify_button = QPushButton("VERIFY EMAIL")
        self.verify_button.clicked.connect(self.handle_verification)

        # Resend button
        self.resend_button = QPushButton("RESEND CODE")
        self.resend_button.clicked.connect(self.resend_code)

        # Arrange widgets
        layout.addStretch()
        layout.addWidget(heading)
        layout.addWidget(instructions)
        layout.addSpacing(20)
        layout.addWidget(self.otp_input)
        layout.addSpacing(10)
        layout.addWidget(self.verify_button)
        layout.addWidget(self.resend_button)
        layout.addStretch()

        self.setLayout(layout)

        # Dark theme
        self.setStyleSheet("""
            QWidget {
                background-color: #101820;
                color: white;
                font-family: Arial;
                font-size: 14px;
            }

            QLineEdit {
                background-color: #1c2b36;
                border: 1px solid #344955;
                border-radius: 8px;
                color: white;
            }

            QLineEdit:focus {
                border: 2px solid #20c997;
            }

            QPushButton {
                background-color: #20c997;
                color: #101820;
                border: none;
                border-radius: 8px;
                padding: 13px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #17a589;
            }
        """)

    # Verify the code entered by the user
    def handle_verification(self):

        otp = self.otp_input.text().strip()

        if len(otp) != 6 or not otp.isdigit():
            QMessageBox.warning(
                self,
                "Invalid Code",
                "Please enter a valid six-digit code."
            )
            return

        success, message = verify_email_otp(self.email, otp)

        if success:
            QMessageBox.information(
                self,
                "Email Verified",
                "Your email has been verified successfully! "
                "You can now sign in."
            )

            self.close()

            # Return to the login screen
            if self.signup_window:
                self.signup_window.close()
                self.signup_window.login_window.show()

        else:
            QMessageBox.warning(
                self,
                "Verification Failed",
                message
            )

    # Send a new verification code
    def resend_code(self):

        success, message = send_verification_otp(self.email)

        if success:
            self.otp_input.clear()

            QMessageBox.information(
                self,
                "New Code Sent",
                message
            )
        else:
            QMessageBox.warning(
                self,
                "Unable to Send Code",
                message
            )
