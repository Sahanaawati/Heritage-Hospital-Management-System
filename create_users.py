import sqlite3
import os

DB_PATH = os.path.join(os.getcwd(), 'database/hospital.db')

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Create users table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
''')

# Add a default admin (Username: admin, Password: admin123)
try:
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", ('admin', 'admin123'))
    conn.commit()
    print("Admin user created successfully!")
except:
    print("Admin user already exists.")

conn.close()