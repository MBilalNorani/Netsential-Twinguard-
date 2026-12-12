
# NetSentinel TwinGuard - Login Screen

import sys
from gui.pages.forgot_password import ForgotPasswordWindow
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit,
    QPushButton, QVBoxLayout, QHBoxLayout,
    QMessageBox, QCheckBox, QFrame
)

from PySide6.QtCore import Qt
from modules.auth import login_user
from gui.pages.signup import SignupWindow


class LoginWindow(QWidget):

    def __init__(self):
        super().__init__()

        # Main window settings
        self.setWindowTitle("NetSentinel TwinGuard")
        self.resize(950, 620)
        self.setMinimumSize(850, 560)

        # Main horizontal layout
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # LEFT SIDE - Welcome panel
        left_panel = QFrame()
        left_panel.setObjectName("leftPanel")

        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(45, 50, 45, 50)

        logo = QLabel("NETSENTINEL")
        logo.setObjectName("logo")

        welcome = QLabel("Welcome to\nTwinGuard")
        welcome.setObjectName("welcome")
        welcome.setWordWrap(True)

        description = QLabel(
            "Intelligent LAN Security\n"
            "Digital Twin Simulation Platform"
        )
        description.setObjectName("description")

        left_layout.addStretch()
        left_layout.addWidget(logo)
        left_layout.addSpacing(35)
        left_layout.addWidget(welcome)
        left_layout.addSpacing(15)
        left_layout.addWidget(description)
        left_layout.addStretch()

        left_panel.setLayout(left_layout)

        # RIGHT SIDE - Login form
        right_panel = QWidget()
        right_layout = QVBoxLayout()

        right_layout.setContentsMargins(65, 45, 65, 45)
        right_layout.setSpacing(15)

        heading = QLabel("Sign In")
        heading.setObjectName("heading")

        subtitle = QLabel("Access your security control center")
        subtitle.setObjectName("subtitle")

        # Username input
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")

        # Password input
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)

        # Show or hide password
        self.show_password = QCheckBox("Show Password")
        self.show_password.toggled.connect(
            lambda checked: self.password_input.setEchoMode(
                QLineEdit.Normal if checked else QLineEdit.Password
            )
        )

        # Forgot password link
        forgot_button = QPushButton("Forgot Password?")
        forgot_button.setObjectName("linkButton")
        forgot_button.clicked.connect(self.forgot_password)

        # Login button
        self.login_button = QPushButton("SIGN IN")
        self.login_button.setObjectName("mainButton")
        self.login_button.clicked.connect(self.handle_login)

        # Signup button
        self.signup_button = QPushButton("CREATE NEW ACCOUNT")
        self.signup_button.setObjectName("secondaryButton")
        self.signup_button.clicked.connect(self.open_signup)

        # Add widgets to right panel
        right_layout.addStretch()
        right_layout.addWidget(heading)
        right_layout.addWidget(subtitle)
        right_layout.addSpacing(25)
        right_layout.addWidget(self.username_input)
        right_layout.addWidget(self.password_input)
        right_layout.addWidget(self.show_password)
        right_layout.addWidget(forgot_button, alignment=Qt.AlignRight)
        right_layout.addSpacing(15)
        right_layout.addWidget(self.login_button)
        right_layout.addWidget(self.signup_button)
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
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#welcome {
                font-size: 39px;
                font-weight: bold;
                color: white;
            }

            QLabel#description {
                color: #a9bac5;
                font-size: 16px;
                line-height: 150%;
            }

            QLabel#heading {
                font-size: 34px;
                font-weight: bold;
                color: #20c997;
            }

            QLabel#subtitle {
                color: #a9bac5;
                font-size: 14px;
            }

            QLineEdit {
                background-color: #1c2b36;
                border: 1px solid #344955;
                border-radius: 8px;
                padding: 15px;
                color: white;
                font-size: 15px;
            }

            QLineEdit:focus {
                border: 2px solid #20c997;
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

            QPushButton#secondaryButton {
                background-color: #263c49;
                color: #20c997;
                border: 1px solid #20c997;
            }

            QPushButton#secondaryButton:hover {
                background-color: #344955;
            }

            QPushButton#linkButton {
                background-color: transparent;
                color: #20c997;
                padding: 5px;
                font-weight: normal;
            }

            QPushButton#linkButton:hover {
                color: white;
            }
        """)

    # Handle login
    
    
    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(
                self,
                "Missing Information",
                "Please enter your username and password."
            )
            return

        success, result = login_user(username, password)

        if success:
            from gui.pages.dashboard import DashboardWindow

            self.dashboard_window = DashboardWindow(result)
            self.dashboard_window.show()
            self.hide()

        else:
            QMessageBox.warning(
                self,
                "Login Failed",
                result
            )



    # Open signup window
    def open_signup(self):

        self.signup_window = SignupWindow(self)
        self.hide()
        self.signup_window.show()

    # Forgot password placeholder
    # Open the password recovery screen
    def forgot_password(self):

        self.forgot_window = ForgotPasswordWindow(self)

        self.hide()
        self.forgot_window.show()


# Start the application
if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = LoginWindow()
    window.show()

    sys.exit(app.exec())
