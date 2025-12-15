import re  # --- BARU: Import module regex ---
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
        self.setGeometry(300, 300, 450, 680) # --- UPDATE: Tinggi ditambah sedikit agar muat note ---
        self.setWindowIcon(QIcon('assets/logo.SVG'))
        
        self.setStyleSheet("background-color: #1e1e2e; font-family: 'Segoe UI', sans-serif;")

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
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 5)
        self.card_frame.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(self.card_frame)
        card_layout.setSpacing(12) # --- UPDATE: Spacing sedikit dirapatkan ---
        card_layout.setContentsMargins(30, 40, 30, 40)

        # Title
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
        separator.setStyleSheet("color: #6c7086; font-size: 12px; margin: 5px 0;")
        card_layout.addWidget(separator)

        # --- FORM REGISTER ---
        reg_label = QLabel("Create New Account")
        reg_label.setAlignment(Qt.AlignCenter)
        reg_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #89b4fa;")
        card_layout.addWidget(reg_label)

        # --- BARU: Placeholder yang informatif ---
        self.reg_username_input = self.create_input("New Username (Min. 5 chars)")
        self.reg_password_input = self.create_input("Password (Min. 8, A-Z, 0-9, symbol)", is_password=True)
        self.reg_confirm_input = self.create_input("Confirm Password", is_password=True)

        self.register_button = QPushButton("Register")
        self.register_button.setCursor(Qt.PointingHandCursor)
        self.register_button.clicked.connect(self.register_account)
        self.style_secondary_button(self.register_button)

        card_layout.addWidget(self.reg_username_input)
        card_layout.addWidget(self.reg_password_input)
        card_layout.addWidget(self.reg_confirm_input)
        card_layout.addWidget(self.register_button)

        # --- BARU: Note Label untuk aturan password ---
        note_text = (
            "* Password must contain:\n"
            "  - Min. 8 characters\n"
            "  - Uppercase & Lowercase letter\n"
            "  - Number & Symbol (!@#$%^&*)"
        )
        self.note_label = QLabel(note_text)
        self.note_label.setStyleSheet("color: #6c7086; font-size: 10px; font-style: italic; margin-top: 5px;")
        self.note_label.setAlignment(Qt.AlignLeft)
        card_layout.addWidget(self.note_label)

        main_layout.addWidget(self.card_frame)
        self.setLayout(main_layout)

    # --- Helper Styling Methods (Sama seperti sebelumnya) ---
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
                font-size: 13px;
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

    # --- Logic ---
    def check_login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        if authenticate_user(username, password):
            user_id = get_user_id(username)
            self.main_window = MainWindow(user_id, username) 
            self.main_window.show()
            self.close()
        else:
            QMessageBox.warning(self, "Login Failed", "Invalid username or password.")

    # --- BARU: Fungsi Validasi Regex ---
    def validate_registration(self, username, password):
        # 1. Validasi Username (Min 5 karakter)
        if len(username) < 5:
            return False, "Username must be at least 5 characters long."
        
        # 2. Validasi Password Length (Min 8 karakter)
        if len(password) < 8:
            return False, "Password must be at least 8 characters long."
        
        # 3. Validasi Password Huruf Besar (Uppercase)
        if not re.search(r"[A-Z]", password):
            return False, "Password must contain at least one uppercase letter."

        # 4. Validasi Password Huruf Kecil (Lowercase)
        if not re.search(r"[a-z]", password):
            return False, "Password must contain at least one lowercase letter."

        # 5. Validasi Password Angka (Digit)
        if not re.search(r"\d", password):
            return False, "Password must contain at least one number."

        # 6. Validasi Password Simbol
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            return False, "Password must contain at least one symbol (!@#$%^&*)."

        return True, "Valid"

    def register_account(self):
        username = self.reg_username_input.text()
        password = self.reg_password_input.text()
        confirm = self.reg_confirm_input.text()

        # --- BARU: Panggil fungsi validasi sebelum lanjut ---
        is_valid, error_message = self.validate_registration(username, password)
        if not is_valid:
            QMessageBox.warning(self, "Weak Password", error_message)
            return
        # ----------------------------------------------------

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