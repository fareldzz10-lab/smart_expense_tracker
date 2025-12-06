import sqlite3
import hashlib
import os
from datetime import datetime

# Path ke database (di folder data/)
DB_PATH = os.path.join(os.path.dirname(__file__), 'expense_tracker.db')

def get_connection():
    """Membuat koneksi ke database SQLite."""
    return sqlite3.connect(DB_PATH)

def initialize_database():
    """Inisialisasi tabel database jika belum ada."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Tabel users untuk login/register
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    ''')
    
    # Tabel transactions dengan user_id untuk pemisahan data per user
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def hash_password(password):
    """Hash password menggunakan SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    """Daftarkan user baru. Return (success, message)."""
    if not username or not password:
        return False, "Username and password cannot be empty."
    
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', 
                       (username, hash_password(password)))
        conn.commit()
        return True, "Registration successful."
    except sqlite3.IntegrityError:
        return False, "Username already exists."
    finally:
        conn.close()

def authenticate_user(username, password):
    """Verifikasi login. Return True jika berhasil, False jika gagal."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT password_hash FROM users WHERE username = ?', (username,))
    result = cursor.fetchone()
    conn.close()
    
    if result and result[0] == hash_password(password):
        return True
    return False

def get_user_id(username):
    """Dapatkan user_id berdasarkan username. Return None jika tidak ditemukan."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
    result = cursor.fetchone()
    conn.close()
    
    return result[0] if result else None

def load_transactions(user_id):
    """Muat semua transaksi untuk user tertentu. Return list of tuples: (id, date, category, amount, description)."""
    if not user_id:
        return []
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # Mengambil ID juga (tx[0]) agar bisa digunakan untuk Edit/Delete
    cursor.execute('SELECT id, date, category, amount, description FROM transactions WHERE user_id = ? ORDER BY date DESC', (user_id,))
    transactions = cursor.fetchall()
    conn.close()
    
    return transactions

def save_transaction(user_id, date, category, amount, description):
    """Simpan transaksi baru untuk user tertentu."""
    if not user_id:
        return
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('INSERT INTO transactions (user_id, date, category, amount, description) VALUES (?, ?, ?, ?, ?)', 
                   (user_id, date, category, amount, description))
    conn.commit()
    conn.close()

# --- FUNGSI BARU UNTUK EDIT DAN DELETE ---

def delete_transaction(transaction_id):
    """Menghapus transaksi berdasarkan ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    conn.commit()
    conn.close()

def update_transaction(transaction_id, date, category, amount, description):
    """Update transaksi yang sudah ada."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE transactions 
        SET date = ?, category = ?, amount = ?, description = ?
        WHERE id = ?
    """, (date, category, amount, description, transaction_id))
    conn.commit()
    conn.close()

# --- FUNGSI LOGIC (TIDAK BERUBAH) ---

def calculate_balance(transactions):
    """Hitung saldo total dari list transaksi (amount positif untuk income, negatif untuk expense)."""
    # tx[3] adalah amount
    return sum(tx[3] for tx in transactions)

def filter_transactions(transactions, start_date, end_date, category):
    """Filter transaksi berdasarkan tanggal dan kategori. Return list yang difilter."""
    filtered = []
    # Convert string date filter ke object date
    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    for tx in transactions:
        # tx[1] adalah date dari database
        try:
            tx_date = datetime.strptime(tx[1], '%Y-%m-%d').date()
        except ValueError:
            continue # Skip jika format tanggal di DB salah
        
        if start <= tx_date <= end:
            # tx[2] adalah category
            if not category or tx[2] == category:
                filtered.append(tx)
    
    return filtered