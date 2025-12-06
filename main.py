import sys
from PyQt5.QtWidgets import QApplication
from gui.login_window import LoginWindow
from data.database import initialize_database


def main():
     # Initialize database tables before starting the application
    initialize_database()

    app = QApplication(sys.argv)
    login_window = LoginWindow()
    login_window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()