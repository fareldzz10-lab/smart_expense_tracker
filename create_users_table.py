import sqlite3
import os

DATABASE_FILE = "expenses.db"

def create_users_table():
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    
    # Buat tabel users jika belum ada
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE,
            password_hash TEXT
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Tabel 'users' berhasil dibuat atau sudah ada.")

if __name__ == "__main__":
    create_users_table()