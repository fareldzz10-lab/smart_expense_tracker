from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, 
    QMessageBox, QHBoxLayout, QFrame, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QColor, QFont
from gui.main_window import MainWindow
from data.database import register_user, authenticate_user, get_user_id

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login - Smart Expense Tracker")
        self.setGeometry(300, 300, 450, 600) # Ukuran disesuaikan agar proporsional
        self.setWindowIcon(QIcon('assets/logo.SVG'))
        
        # Background utama
        self.setStyleSheet("background-color: #1e1e2e; font-family: 'Segoe UI', sans-serif;")

        # Main Layout (Center Alignment)
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignCenter)
        main_layout.setContentsMargins(50, 50, 50, 50)

        # --- CARD CONTAINER ---
        self.card_frame = QFrame()
        self.card_frame.setStyleSheet("""
            QFrame {
                background-color: #2b2b3b;
                border-radius: 20px;
                border: 1px solid #3a3a4a;
            }
        """)
        
        # Shadow Effect untuk Card
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 5)
        self.card_frame.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(self.card_frame)
        card_layout.setSpacing(15)
        card_layout.setContentsMargins(30, 40, 30, 40)

        # Title / Logo Placeholder
        title_label = QLabel("Welcome Back")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #cdd6f4; margin-bottom: 10px;")
        card_layout.addWidget(title_label)

        # --- FORM LOGIN ---
        self.username_input = self.create_input("Username")
        self.password_input = self.create_input("Password", is_password=True)

        self.login_button = QPushButton("LOGIN")
        self.login_button.setCursor(Qt.PointingHandCursor)
        self.login_button.clicked.connect(self.check_login)
        self.style_primary_button(self.login_button)

        card_layout.addWidget(self.username_input)
        card_layout.addWidget(self.password_input)
        card_layout.addWidget(self.login_button)

        # Separator
        separator = QLabel("──────  OR  ──────")
        separator.setAlignment(Qt.AlignCenter)
        separator.setStyleSheet("color: #6c7086; font-size: 12px; margin: 10px 0;")
        card_layout.addWidget(separator)

        # --- FORM REGISTER ---
        reg_label = QLabel("Create New Account")
        reg_label.setAlignment(Qt.AlignCenter)
        reg_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #89b4fa;")
        card_layout.addWidget(reg_label)

        self.reg_username_input = self.create_input("New Username")
        self.reg_password_input = self.create_input("New Password", is_password=True)
        self.reg_confirm_input = self.create_input("Confirm Password", is_password=True)

        self.register_button = QPushButton("Register")
        self.register_button.setCursor(Qt.PointingHandCursor)
        self.register_button.clicked.connect(self.register_account)
        self.style_secondary_button(self.register_button)

        card_layout.addWidget(self.reg_username_input)
        card_layout.addWidget(self.reg_password_input)
        card_layout.addWidget(self.reg_confirm_input)
        card_layout.addWidget(self.register_button)

        main_layout.addWidget(self.card_frame)
        self.setLayout(main_layout)

    # --- Helper Styling Methods ---
    def create_input(self, placeholder, is_password=False):
        inp = QLineEdit()
        inp.setPlaceholderText(placeholder)
        if is_password:
            inp.setEchoMode(QLineEdit.Password)
        inp.setStyleSheet("""
            QLineEdit {
                background-color: #181825;
                border: 2px solid #313244;
                border-radius: 10px;
                padding: 10px;
                color: #cdd6f4;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
                background-color: #1e1e2e;
            }
        """)
        return inp

    def style_primary_button(self, btn):
        btn.setStyleSheet("""
            QPushButton {
                background-color: #89b4fa;
                color: #1e1e2e;
                font-weight: bold;
                border-radius: 10px;
                padding: 12px;
                font-size: 14px;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background-color: #b4befe;
            }
            QPushButton:pressed {
                background-color: #74c7ec;
            }
        """)

    def style_secondary_button(self, btn):
        btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 2px solid #45475a;
                color: #cdd6f4;
                font-weight: bold;
                border-radius: 10px;
                padding: 8px;
            }
            QPushButton:hover {
                border-color: #89b4fa;
                color: #89b4fa;
            }
        """)

    # --- Logic (Tetap Sama) ---
    def check_login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        if authenticate_user(username, password):
            user_id = get_user_id(username)
            
            # --- BAGIAN INI YANG DIUBAH ---
            # Kita kirim 'user_id' DAN 'username' ke MainWindow
            self.main_window = MainWindow(user_id, username) 
            # ------------------------------
            
            self.main_window.show()
            self.close()
        else:
            QMessageBox.warning(self, "Login Failed", "Invalid username or password.")

    def register_account(self):
        username = self.reg_username_input.text()
        password = self.reg_password_input.text()
        confirm = self.reg_confirm_input.text()
        if password != confirm:
            QMessageBox.warning(self, "Registration Failed", "Passwords do not match.")
            return
        success, message = register_user(username, password)
        if success:
            QMessageBox.information(self, "Success", message)
            self.reg_username_input.clear()
            self.reg_password_input.clear()
            self.reg_confirm_input.clear()
        else:
            QMessageBox.warning(self, "Registration Failed", message)