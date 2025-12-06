from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, 
    QTableWidget, QTableWidgetItem, QComboBox, QDateEdit, QMessageBox, 
    QFrame, QHeaderView, QGraphicsDropShadowEffect, QAbstractItemView, 
    QSizePolicy, QScrollArea, QMenu, QDialog, QDialogButtonBox, QFormLayout
)
from PyQt5.QtCore import QDate, Qt, QSize
from PyQt5.QtGui import QIcon, QColor, QFont, QCursor
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import pandas as pd

# --- IMPORT LOGIC ---
# Pastikan data/database.py sudah memiliki update_transaction & delete_transaction
from data.database import (
    load_transactions, save_transaction, calculate_balance, 
    filter_transactions, delete_transaction, update_transaction
)
from utils.visualization import generate_income_expense_charts

# --- CLASS TAMBAHAN: EDIT DIALOG ---
class EditTransactionDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Transaction")
        self.setFixedWidth(400)
        self.setStyleSheet("background-color: white; font-size: 13px;")
        
        self.data = data # (id, date, category, amount, desc)
        self.layout = QVBoxLayout(self)

        # Form Inputs
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("yyyy-MM-dd")
        self.date_edit.setDate(QDate.fromString(data[1], "yyyy-MM-dd"))

        self.type_combo = QComboBox()
        self.type_combo.addItems(["Expense", "Income"])
        
        self.category_combo = QComboBox()
        self.category_combo.setEditable(True)
        
        # Setup logic kategori & tipe berdasarkan data lama
        old_amount = float(data[3])
        if old_amount < 0:
            self.type_combo.setCurrentText("Expense")
            self.amount_edit = QLineEdit(str(abs(old_amount)))
        else:
            self.type_combo.setCurrentText("Income")
            self.amount_edit = QLineEdit(str(old_amount))

        self.on_type_changed(self.type_combo.currentIndex()) # Isi combo kategori
        self.category_combo.setCurrentText(data[2]) # Set kategori lama
        self.type_combo.currentIndexChanged.connect(self.on_type_changed)

        self.desc_edit = QLineEdit(data[4])

        # Layout Form
        form = QFormLayout()
        form.addRow("Date:", self.date_edit)
        form.addRow("Type:", self.type_combo)
        form.addRow("Category:", self.category_combo)
        form.addRow("Amount (Rp):", self.amount_edit)
        form.addRow("Description:", self.desc_edit)
        self.layout.addLayout(form)

        # Tombol Save/Cancel
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        self.layout.addWidget(buttons)

    def on_type_changed(self, index):
        self.category_combo.clear()
        if index == 0: # Expense
            self.category_combo.addItems(["Food", "Transport", "Entertainment", "Shopping", "Utilities", "Health", "Education", "Housing", "Other"])
        else: # Income
            self.category_combo.addItems(["Salary", "Bonus", "Freelance", "Investment", "Business", "Gift", "Other"])

    def get_data(self):
        try:
            val = float(self.amount_edit.text())
            amount = -val if self.type_combo.currentText() == "Expense" else val
        except ValueError:
            amount = 0
            
        return (
            self.date_edit.date().toString("yyyy-MM-dd"),
            self.category_combo.currentText(),
            amount,
            self.desc_edit.text()
        )

# --- MAIN WINDOW ---
class MainWindow(QWidget):
    def __init__(self, user_id=None, username="Guest", login_window=None):
        super().__init__()
        self.username = username
        self.user_id = user_id
        self.login_window = login_window 
        
        self.setWindowTitle(f"Expense Dashboard - {self.username}")
        self.resize(1200, 800) 
        self.setWindowIcon(QIcon('assets/logo.SVG'))

        # Data Init
        self.transactions = load_transactions(self.user_id) if self.user_id else []
        self.filtered_transactions = self.transactions.copy()

        # Setup UI
        self.setup_styles()
        self.init_ui()

    def init_ui(self):
        # --- MAIN LAYOUT ---
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # =========================================
        # 1. LEFT SIDEBAR
        # =========================================
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(280)
        
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(20, 30, 20, 30)
        sidebar_layout.setSpacing(20)

        # Profile
        profile_container = QFrame()
        p_layout = QVBoxLayout(profile_container)
        p_layout.setContentsMargins(0,0,0,0)
        
        lbl_icon = QLabel("👤")
        lbl_icon.setObjectName("AvatarIcon")
        lbl_icon.setAlignment(Qt.AlignCenter)
        lbl_icon.setFixedSize(60, 60)
        
        icon_wrapper = QHBoxLayout()
        icon_wrapper.addStretch()
        icon_wrapper.addWidget(lbl_icon)
        icon_wrapper.addStretch()
        
        lbl_welcome = QLabel("Welcome back,")
        lbl_welcome.setObjectName("TextMuted")
        lbl_welcome.setAlignment(Qt.AlignCenter)
        
        lbl_user = QLabel(self.username)
        lbl_user.setObjectName("SidebarUser")
        lbl_user.setAlignment(Qt.AlignCenter)
        
        p_layout.addLayout(icon_wrapper)
        p_layout.addSpacing(10)
        p_layout.addWidget(lbl_welcome)
        p_layout.addWidget(lbl_user)
        sidebar_layout.addWidget(profile_container)

        # Balance Card
        self.balance_card = QFrame()
        self.balance_card.setObjectName("BalanceCard")
        self.add_shadow(self.balance_card, color=QColor(99, 102, 241, 80), radius=15)
        balance_layout = QVBoxLayout(self.balance_card)
        balance_layout.setContentsMargins(15, 15, 15, 15)
        
        lbl_bal_title = QLabel("Total Balance")
        lbl_bal_title.setStyleSheet("color: #e0e7ff; font-size: 12px; font-weight: 500;")
        self.lbl_balance_val = QLabel("Rp 0")
        self.lbl_balance_val.setStyleSheet("color: #ffffff; font-size: 22px; font-weight: 800;")
        
        balance_layout.addWidget(lbl_bal_title)
        balance_layout.addWidget(self.lbl_balance_val)
        sidebar_layout.addWidget(self.balance_card)

        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setObjectName("SidebarLine")
        sidebar_layout.addWidget(line)

        # Filter Controls
        lbl_filter = QLabel("FILTER TRANSACTIONS")
        lbl_filter.setObjectName("SectionHeader")
        sidebar_layout.addWidget(lbl_filter)

        filter_form = QVBoxLayout()
        filter_form.setSpacing(10)

        self.start_date_filter = QDateEdit(QDate.currentDate().addMonths(-1))
        self.start_date_filter.setCalendarPopup(True)
        self.start_date_filter.setDisplayFormat("dd MMM yyyy")
        
        self.end_date_filter = QDateEdit(QDate.currentDate())
        self.end_date_filter.setCalendarPopup(True)
        self.end_date_filter.setDisplayFormat("dd MMM yyyy")
        
        self.category_filter = QComboBox()
        self.category_filter.addItems(["All Categories", "Food", "Transport", "Shopping", "Utilities", "Salary", "Freelance", "Other"])
        
        btn_filter = QPushButton("Apply Filters")
        btn_filter.setObjectName("BtnSidebar")
        btn_filter.setCursor(Qt.PointingHandCursor)
        btn_filter.clicked.connect(self.apply_filter)

        filter_form.addWidget(self.create_sidebar_label("From Date"))
        filter_form.addWidget(self.start_date_filter)
        filter_form.addWidget(self.create_sidebar_label("To Date"))
        filter_form.addWidget(self.end_date_filter)
        filter_form.addWidget(self.create_sidebar_label("Category"))
        filter_form.addWidget(self.category_filter)
        filter_form.addSpacing(5)
        filter_form.addWidget(btn_filter)
        
        sidebar_layout.addLayout(filter_form)
        sidebar_layout.addStretch() 

        # Logout Button
        btn_logout = QPushButton("Sign Out")
        btn_logout.setObjectName("BtnLogout")
        btn_logout.setCursor(Qt.PointingHandCursor)
        btn_logout.clicked.connect(self.logout)
        sidebar_layout.addWidget(btn_logout)

        main_layout.addWidget(self.sidebar)

        # =========================================
        # 2. RIGHT CONTENT AREA
        # =========================================
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setObjectName("MainScroll")
        
        content_widget = QWidget()
        content_widget.setObjectName("ContentArea")
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(30, 30, 30, 30)
        content_layout.setSpacing(20)

        # -- ADD TRANSACTION FORM --
        form_frame = QFrame()
        form_frame.setObjectName("WhiteCard")
        self.add_shadow(form_frame)
        
        form_outer = QVBoxLayout(form_frame)
        form_outer.setContentsMargins(20, 20, 20, 20)
        form_outer.setSpacing(10)
        
        lbl_add_title = QLabel("Add New Transaction")
        lbl_add_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #1e293b;")
        form_outer.addWidget(lbl_add_title)

        form_layout = QHBoxLayout()
        form_layout.setSpacing(12)

        self.type_input = QComboBox()
        self.type_input.addItems(["Expense", "Income"])
        self.type_input.setFixedWidth(100)
        self.type_input.currentIndexChanged.connect(self.on_type_changed)
        
        self.date_input = QDateEdit(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd/MM/yyyy")
        self.date_input.setFixedWidth(120)
        
        self.category_input = QComboBox()
        self.category_input.setEditable(True)
        self.category_input.setFixedWidth(140)
        self.on_type_changed(0) 
        
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("Rp 0")
        self.amount_input.setAlignment(Qt.AlignRight)
        
        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("Description (Optional)")

        btn_add = QPushButton("Add Record")
        btn_add.setObjectName("BtnPrimary")
        btn_add.setCursor(Qt.PointingHandCursor)
        btn_add.clicked.connect(self.add_transaction)

        form_layout.addWidget(self.create_v_label("Type", self.type_input))
        form_layout.addWidget(self.create_v_label("Date", self.date_input))
        form_layout.addWidget(self.create_v_label("Category", self.category_input))
        form_layout.addWidget(self.create_v_label("Amount", self.amount_input, stretch=1))
        form_layout.addWidget(self.create_v_label("Note", self.desc_input, stretch=2))
        
        btn_container = QWidget()
        btn_v = QVBoxLayout(btn_container)
        btn_v.setContentsMargins(0,0,0,0)
        btn_v.addStretch()
        btn_v.addWidget(btn_add)
        form_layout.addWidget(btn_container)
        
        form_outer.addLayout(form_layout)
        content_layout.addWidget(form_frame)

        # -- TABLE SECTION --
        table_container = QFrame()
        table_container.setObjectName("WhiteCard")
        self.add_shadow(table_container)
        t_layout = QVBoxLayout(table_container)
        t_layout.setContentsMargins(20, 20, 20, 20)
        
        t_header = QHBoxLayout()
        lbl_recent = QLabel("Recent Transactions")
        lbl_recent.setStyleSheet("color: #0f172a; font-size: 16px; font-weight: 800;")
        t_header.addWidget(lbl_recent)
        
        # Info label untuk user
        lbl_hint = QLabel("(Right-click on row to Edit/Delete)")
        lbl_hint.setStyleSheet("color: #64748b; font-size: 11px; font-style: italic;")
        t_header.addWidget(lbl_hint)
        
        t_header.addStretch()
        t_layout.addLayout(t_header)

        self.table = QTableWidget()
        self.table.setMinimumHeight(300)
        self.table.setAlternatingRowColors(False)
        self.table.setShowGrid(False)
        self.table.setFrameShape(QFrame.NoFrame)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setFocusPolicy(Qt.NoFocus)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        
        # --- AKTIFKAN KLIK KANAN ---
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        
        t_layout.addWidget(self.table)
        content_layout.addWidget(table_container)

        # -- CHART SECTION --
        chart_container = QFrame()
        chart_container.setObjectName("WhiteCard")
        self.add_shadow(chart_container)
        c_layout = QVBoxLayout(chart_container)
        c_layout.setContentsMargins(20, 20, 20, 20)
        
        lbl_chart = QLabel("Analytics Overview")
        lbl_chart.setStyleSheet("color: #0f172a; font-size: 16px; font-weight: 800;")
        c_layout.addWidget(lbl_chart)

        self.chart_canvas = FigureCanvas(Figure(figsize=(10, 5), facecolor='#ffffff'))
        self.chart_canvas.setMinimumHeight(400) 
        self.chart_canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        c_layout.addWidget(self.chart_canvas)
        
        content_layout.addWidget(chart_container)
        
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)

        # Final Init
        self.update_balance_display()
        self.update_table()
        self.apply_filter() 

    # --- NEW: CONTEXT MENU (EDIT/DELETE) ---
    def show_context_menu(self, pos):
        index = self.table.indexAt(pos)
        if not index.isValid():
            return
            
        menu = QMenu(self)
        menu.setStyleSheet("QMenu { background-color: white; border: 1px solid #cbd5e1; } QMenu::item { padding: 8px 20px; } QMenu::item:selected { background-color: #f1f5f9; }")
        
        edit_action = menu.addAction("✏️ Edit Transaction")
        delete_action = menu.addAction("🗑️ Delete Transaction")
        
        action = menu.exec_(self.table.viewport().mapToGlobal(pos))
        
        if action == delete_action:
            self.delete_transaction_action()
        elif action == edit_action:
            self.edit_transaction_action()

    def delete_transaction_action(self):
        row = self.table.currentRow()
        if row < 0: return

        # Ambil ID dari UserRole (Disimpan di kolom 0)
        item = self.table.item(row, 0)
        tx_id = item.data(Qt.UserRole)
        
        confirm = QMessageBox.question(self, "Confirm Delete", 
                                       "Are you sure you want to delete this transaction?", 
                                       QMessageBox.Yes | QMessageBox.No)
        
        if confirm == QMessageBox.Yes:
            delete_transaction(tx_id)
            self.refresh_data()
            QMessageBox.information(self, "Success", "Transaction deleted.")

    def edit_transaction_action(self):
        row = self.table.currentRow()
        if row < 0: return

        # Ambil ID
        item = self.table.item(row, 0)
        tx_id = item.data(Qt.UserRole)
        
        # Cari data asli di self.filtered_transactions berdasarkan ID
        tx_data = next((tx for tx in self.filtered_transactions if tx[0] == tx_id), None)
        
        if not tx_data: return

        dialog = EditTransactionDialog(self, tx_data)
        if dialog.exec_() == QDialog.Accepted:
            new_date, new_cat, new_amt, new_desc = dialog.get_data()
            if new_amt == 0:
                QMessageBox.warning(self, "Error", "Invalid amount.")
                return
                
            update_transaction(tx_id, new_date, new_cat, new_amt, new_desc)
            self.refresh_data()
            QMessageBox.information(self, "Success", "Transaction updated.")

    def refresh_data(self):
        """Helper to reload data after edit/delete"""
        self.transactions = load_transactions(self.user_id)
        self.apply_filter()
        self.update_balance_display()

    # --- HELPERS ---
    def add_shadow(self, widget, color=QColor(0, 0, 0, 15), radius=10):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setColor(color) 
        shadow.setOffset(0, 5)
        widget.setGraphicsEffect(shadow)

    def create_v_label(self, text, widget, stretch=0):
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(0,0,0,0)
        l.setSpacing(6)
        lbl = QLabel(text)
        lbl.setStyleSheet("color: #64748b; font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;")
        l.addWidget(lbl)
        l.addWidget(widget)
        if stretch > 0:
            l.setStretchFactor(widget, stretch)
        return w
    
    def create_sidebar_label(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet("color: #94a3b8; font-size: 11px; font-weight: 500;")
        return lbl

    def setup_styles(self):
        self.setStyleSheet("""
            /* GLOBAL RESET */
            QWidget {
                font-family: 'Segoe UI', 'Helvetica Neue', sans-serif;
                font-size: 13px;
                color: #334155;
            }
            
            /* SCROLLBAR STYLING */
            QScrollBar:vertical {
                border: none;
                background: #f1f5f9;
                width: 10px;
                margin: 0px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #cbd5e1;
                min-height: 20px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover { background: #94a3b8; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }

            /* SIDEBAR STYLE */
            #Sidebar {
                background-color: #111827;
                border: none;
            }
            #AvatarIcon {
                background-color: #374151;
                border-radius: 30px; 
                font-size: 28px;
                border: 2px solid #4b5563;
            }
            #SidebarUser {
                font-size: 16px; 
                font-weight: bold; 
                color: #f9fafb;
                margin-top: 5px;
            }
            #TextMuted { color: #9ca3af; font-size: 11px; }
            #SidebarLine { color: #374151; }
            #SectionHeader {
                color: #6b7280; 
                font-weight: 700; 
                font-size: 10px; 
                letter-spacing: 1.2px;
                margin-top: 10px;
                margin-bottom: 5px;
            }

            /* CONTENT AREA & SCROLL */
            #MainScroll { background-color: #f8fafc; border: none; }
            #ContentArea { background-color: #f8fafc; }

            /* CARDS */
            #WhiteCard {
                background-color: #ffffff;
                border-radius: 12px;
                border: 1px solid #f1f5f9;
            }
            
            /* BALANCE CARD */
            #BalanceCard {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #6366f1, stop:1 #4338ca);
                border-radius: 12px;
            }

            /* FORM INPUTS */
            QLineEdit, QComboBox, QDateEdit {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                padding: 8px 10px;
                color: #1e293b;
                selection-background-color: #6366f1;
            }
            #Sidebar QLineEdit, #Sidebar QComboBox, #Sidebar QDateEdit {
                background-color: #1f2937;
                border: 1px solid #374151;
                color: #f3f4f6;
            }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
                border: 1px solid #6366f1;
                background-color: #ffffff;
            }

            /* BUTTONS */
            #BtnPrimary {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4f46e5, stop:1 #4338ca);
                color: white;
                font-weight: 600;
                border-radius: 6px;
                padding: 8px 20px;
                border: none;
            }
            #BtnPrimary:hover { 
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #6366f1, stop:1 #4f46e5);
            }
            #BtnPrimary:pressed { background-color: #312e81; }

            #BtnSidebar {
                background-color: #374151;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px;
                font-weight: 500;
            }
            #BtnSidebar:hover { background-color: #4b5563; }
            
            #BtnLogout {
                background-color: transparent;
                border: 1px solid #ef4444;
                color: #ef4444;
                font-weight: 600;
                border-radius: 6px;
                padding: 8px;
            }
            #BtnLogout:hover { background-color: #ef4444; color: white; }

            /* TABLE STYLING - MODIFIED UNTUK MENGHILANGKAN GARIS */
            QTableWidget {
                background-color: white;
                gridline-color: transparent;
                border: none;
            }
            QTableWidget::item {
                padding-left: 10px;
                padding-right: 10px;
                padding-top: 12px; /* Sedikit menambah padding agar lebih lega */
                padding-bottom: 12px;
                border: none; /* Menghilangkan garis bawah pada setiap baris */
                color: #334155;
            }
            QTableWidget::item:selected {
                background-color: #f5f3ff;
                color: #4338ca;
            }
            QHeaderView::section {
                background-color: white;
                color: #94a3b8;
                padding: 10px;
                border: none; /* Menghilangkan garis bawah pada header */
                font-weight: 700;
                text-transform: uppercase;
                font-size: 11px;
                letter-spacing: 0.5px;
            }
        """)

    # --- LOGIC METHODS ---

    def on_type_changed(self, index):
        self.category_input.clear()
        if index == 0: # Expense
            self.category_input.addItems(["Food", "Transport", "Entertainment", "Shopping", "Utilities", "Health", "Education", "Housing", "Other"])
        else: # Income
            self.category_input.addItems(["Salary", "Bonus", "Freelance", "Investment", "Business", "Gift", "Other"])

    def add_transaction(self):
        date = self.date_input.date().toString("yyyy-MM-dd")
        category = self.category_input.currentText().strip()
        if not category:
            QMessageBox.warning(self, "Input Error", "Please select a category.")
            return
        
        try:
            val_text = self.amount_input.text().replace('Rp', '').replace('.', '').replace(',', '').strip()
            val = float(val_text) if val_text else 0
            if val <= 0: raise ValueError
            amount = -val if self.type_input.currentText() == "Expense" else val
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Please enter a valid positive number.")
            return
            
        save_transaction(self.user_id, date, category, amount, self.desc_input.text())
        self.refresh_data()
        self.amount_input.clear()
        self.desc_input.clear()

    def apply_filter(self):
        start = self.start_date_filter.date().toString("yyyy-MM-dd")
        end = self.end_date_filter.date().toString("yyyy-MM-dd")
        cat = self.category_filter.currentText()
        if cat == "All Categories": cat = ""
        
        self.filtered_transactions = filter_transactions(self.transactions, start, end, cat)
        self.update_table()
        self.update_chart()

    def update_balance_display(self):
        balance = calculate_balance(self.transactions)
        self.lbl_balance_val.setText(f"Rp {balance:,.0f}")

    def update_table(self):
        self.table.setRowCount(len(self.filtered_transactions))
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Date", "Type", "Category", "Amount", "Description"])
        
        for i, tx in enumerate(self.filtered_transactions):
            # tx format: (id, date, category, amount, description)
            
            # Tentukan Tipe dan Warna
            t_type = "Income" if tx[3] > 0 else "Expense"
            
            # Warna untuk Income (Hijau) dan Expense (Merah)
            color = QColor("#16a34a") if t_type == "Income" else QColor("#dc2626") 

            # 1. Date (Biarkan default)
            self.table.setItem(i, 0, QTableWidgetItem(tx[1]))
            
            # 2. Type (TERAPKAN WARNA)
            item_type = QTableWidgetItem(t_type)
            item_type.setForeground(color) 
            item_type.setFont(QFont("Segoe UI", 9, QFont.Bold)) 
            self.table.setItem(i, 1, item_type)
            
            # 3. Category (Biarkan default)
            self.table.setItem(i, 2, QTableWidgetItem(tx[2]))
            
            # 4. Amount (TERAPKAN WARNA)
            amt_str = f"Rp {abs(tx[3]):,.0f}"
            item_amt = QTableWidgetItem(amt_str)
            item_amt.setForeground(color) 
            item_amt.setFont(QFont("Segoe UI", 9, QFont.Bold)) 
            self.table.setItem(i, 3, item_amt)
            
            # 5. Description (TERAPKAN WARNA di sini)
            item_desc = QTableWidgetItem(tx[4])
            item_desc.setForeground(color) # <--- Perbaikan: Set warna teks
            self.table.setItem(i, 4, item_desc)

    def update_chart(self):
        fig = generate_income_expense_charts(self.filtered_transactions)
        self.chart_canvas.figure = fig
        self.chart_canvas.draw()

    def logout(self):
        reply = QMessageBox.question(self, 'Logout Confirmation', 
            "Are you sure you want to sign out?", 
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            self.close()
            if self.login_window:
                self.login_window.show()