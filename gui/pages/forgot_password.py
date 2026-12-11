
# NetSentinel TwinGuard - Forgot Password Screen

from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QMessageBox,
    QFrame, QStackedWidget, QCheckBox
)

from PySide6.QtCore import Qt

from core.password_reset import (
    send_password_reset_otp,
    verify_password_reset_otp,
    reset_password
)


class ForgotPasswordWindow(QWidget):

    def __init__(self, login_window=None):
        super().__init__()

        self.login_window = login_window
        self.email = ""
        self.verified_otp = ""

        # Window settings
        self.setWindowTitle("NetSentinel - Password Recovery")
        self.resize(950, 650)
        self.setMinimumSize(800, 580)

        # Main layout
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # LEFT PANEL
        left_panel = QFrame()
        left_panel.setObjectName("leftPanel")

        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(40, 50, 40, 50)

        logo = QLabel("NETSENTINEL")
        logo.setObjectName("logo")

        welcome = QLabel("Account\nRecovery")
        welcome.setObjectName("welcome")

        description = QLabel(
            "Regain access to your account.\n"
            "Your security is our priority."
        )
        description.setObjectName("description")

        security = QLabel("● SECURE PASSWORD RECOVERY")
        security.setObjectName("security")

        left_layout.addStretch()
        left_layout.addWidget(logo)
        left_layout.addSpacing(40)
        left_layout.addWidget(welcome)
        left_layout.addSpacing(20)
        left_layout.addWidget(description)
        left_layout.addSpacing(35)
        left_layout.addWidget(security)
        left_layout.addStretch()

        left_panel.setLayout(left_layout)

        # RIGHT PANEL
        right_panel = QWidget()
        right_layout = QVBoxLayout()

        right_layout.setContentsMargins(55, 40, 55, 40)

        # Three-stage stacked interface
        self.pages = QStackedWidget()

        self.pages.addWidget(self.create_email_page())
        self.pages.addWidget(self.create_otp_page())
        self.pages.addWidget(self.create_password_page())

        right_layout.addStretch()
        right_layout.addWidget(self.pages)
        right_layout.addStretch()

        right_panel.setLayout(right_layout)

        main_layout.addWidget(left_panel, 1)
        main_layout.addWidget(right_panel, 1)

        self.setLayout(main_layout)

        # Overall styling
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

            QLabel#security {
                color: #20c997;
                font-size: 11px;
                font-weight: bold;
            }

            QLabel#heading {
                color: #20c997;
                font-size: 29px;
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
                padding: 14px;
                color: white;
                font-size: 14px;
            }

            QLineEdit:focus {
                border: 2px solid #20c997;
                background-color: #203441;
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

            QPushButton#secondaryButton {
                background-color: #263c49;
                color: #20c997;
                border: 1px solid #20c997;
            }

            QPushButton#secondaryButton:hover {
                background-color: #344955;
            }

            QCheckBox {
                color: #a9bac5;
            }
        """)

    # Create a reusable page heading
    def create_heading(self, title, subtitle):

        heading = QLabel(title)
        heading.setObjectName("heading")

        description = QLabel(subtitle)
        description.setObjectName("subtitle")
        description.setWordWrap(True)

        return heading, description

    # STAGE 1: Enter email address
    def create_email_page(self):

        page = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(16)

        heading, subtitle = self.create_heading(
            "Forgot Password?",
            "Enter your registered email to receive a reset code."
        )

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter registered email")

        self.send_button = QPushButton("SEND RESET CODE  →")
        self.send_button.setObjectName("mainButton")
        self.send_button.clicked.connect(self.send_code)

        back_button = QPushButton("← BACK TO LOGIN")
        back_button.setObjectName("secondaryButton")
        back_button.clicked.connect(self.go_to_login)

        layout.addWidget(heading)
        layout.addWidget(subtitle)
        layout.addSpacing(25)
        layout.addWidget(self.email_input)
        layout.addWidget(self.send_button)
        layout.addWidget(back_button)

        page.setLayout(layout)
        return page

    # STAGE 2: Enter OTP
    def create_otp_page(self):

        page = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(16)

        heading, subtitle = self.create_heading(
            "Verify Your Identity",
            "Enter the six-digit reset code sent to your email."
        )

        self.otp_input = QLineEdit()
        self.otp_input.setPlaceholderText("Enter 6-digit code")
        self.otp_input.setMaxLength(6)
        self.otp_input.setAlignment(Qt.AlignCenter)

        self.verify_button = QPushButton("VERIFY CODE  →")
        self.verify_button.setObjectName("mainButton")
        self.verify_button.clicked.connect(self.verify_code)

        self.resend_button = QPushButton("RESEND CODE")
        self.resend_button.setObjectName("secondaryButton")
        self.resend_button.clicked.connect(self.resend_code)

        back_button = QPushButton("← BACK")
        back_button.setObjectName("secondaryButton")
        back_button.clicked.connect(
            lambda: self.pages.setCurrentIndex(0)
        )

        layout.addWidget(heading)
        layout.addWidget(subtitle)
        layout.addSpacing(25)
        layout.addWidget(self.otp_input)
        layout.addWidget(self.verify_button)
        layout.addWidget(self.resend_button)
        layout.addWidget(back_button)

        page.setLayout(layout)
        return page

    # STAGE 3: Create a new password
    def create_password_page(self):

        page = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(16)

        heading, subtitle = self.create_heading(
            "Create New Password",
            "Choose a new password for your account."
        )

        self.new_password = QLineEdit()
        self.new_password.setPlaceholderText("New password")
        self.new_password.setEchoMode(QLineEdit.Password)

        self.confirm_password = QLineEdit()
        self.confirm_password.setPlaceholderText("Confirm new password")
        self.confirm_password.setEchoMode(QLineEdit.Password)

        self.show_password = QCheckBox("Show passwords")
        self.show_password.toggled.connect(self.toggle_password)

        self.reset_button = QPushButton("UPDATE PASSWORD")
        self.reset_button.setObjectName("mainButton")
        self.reset_button.clicked.connect(self.update_password)

        layout.addWidget(heading)
        layout.addWidget(subtitle)
        layout.addSpacing(25)
        layout.addWidget(self.new_password)
        layout.addWidget(self.confirm_password)
        layout.addWidget(self.show_password)
        layout.addSpacing(10)
        layout.addWidget(self.reset_button)

        page.setLayout(layout)
        return page

    # Send reset code
    def send_code(self):

        email = self.email_input.text().strip().lower()

        if not email:
            QMessageBox.warning(
                self, "Missing Email",
                "Please enter your registered email."
            )
            return

        self.send_button.setEnabled(False)
        self.send_button.setText("SENDING CODE...")

        try:
            success, message = send_password_reset_otp(email)
        finally:
            self.send_button.setEnabled(True)
            self.send_button.setText("SEND RESET CODE  →")

        # Keep the response generic to avoid revealing account existence
        self.email = email

        if success:
            QMessageBox.information(
                self, "Password Recovery",
                message
            )

            self.pages.setCurrentIndex(1)

        else:
            QMessageBox.warning(
                self, "Request Failed",
                message
            )

    # Verify reset code
    def verify_code(self):

        otp = self.otp_input.text().strip()

        if len(otp) != 6 or not otp.isdigit():
            QMessageBox.warning(
                self, "Invalid Code",
                "Enter a valid six-digit code."
            )
            return

        success, message = verify_password_reset_otp(
            self.email, otp
        )

        if success:
            self.verified_otp = otp
            QMessageBox.information(
                self, "Code Verified", message
            )

            self.pages.setCurrentIndex(2)

        else:
            QMessageBox.warning(
                self, "Verification Failed", message
            )

    # Request another reset code
    def resend_code(self):

        success, message = send_password_reset_otp(self.email)

        if success:
            self.otp_input.clear()

            QMessageBox.information(
                self, "Reset Code", message
            )

        else:
            QMessageBox.warning(
                self, "Resend Failed", message
            )

    # Show or hide passwords
    def toggle_password(self, checked):

        mode = QLineEdit.Normal if checked else QLineEdit.Password

        self.new_password.setEchoMode(mode)
        self.confirm_password.setEchoMode(mode)

    # Update password
    def update_password(self):

        new_password = self.new_password.text()
        confirm_password = self.confirm_password.text()

        if not new_password or not confirm_password:
            QMessageBox.warning(
                self, "Missing Information",
                "Please fill in both password fields."
            )
            return

        if new_password != confirm_password:
            QMessageBox.warning(
                self, "Password Mismatch",
                "Your passwords do not match."
            )
            return

        self.reset_button.setEnabled(False)
        self.reset_button.setText("UPDATING PASSWORD...")

        try:
            success, message = reset_password(
                self.email,
                self.verified_otp,
                new_password
            )
        finally:
            self.reset_button.setEnabled(True)
            self.reset_button.setText("UPDATE PASSWORD")

        if success:

            QMessageBox.information(
                self, "Password Updated",
                "Your password has been changed successfully. "
                "You can now sign in."
            )

            self.close()

            if self.login_window:
                self.login_window.show()

        else:
            QMessageBox.warning(
                self, "Reset Failed", message
            )

    # Return to login
    def go_to_login(self):

        self.close()

        if self.login_window:
            self.login_window.show()
