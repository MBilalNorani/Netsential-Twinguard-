
import sys

from PySide6.QtWidgets import QApplication

from database.db import initialize_database
from gui.pages.login import LoginWindow


def main():
    # Initialize the application database
    initialize_database()

    # Start the Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("NetSentinel TwinGuard")

    # Open login window
    window = LoginWindow()
    window.show()

    # Keep the application running
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
