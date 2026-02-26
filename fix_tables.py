import sqlite3
import os

# 1. Point to the EXACT path your app uses
# Adjust this string if your folder name is different
db_path = os.path.join('web_app', 'database', 'hospital.db')

if not os.path.exists(db_path):
    print(f"❌ Error: {db_path} not found. Searching for other locations...")
    # Fallback check
    db_path = 'hospital.db'

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create the prescriptions table in the ACTUAL database
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prescriptions (
            prescription_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            medication TEXT,
            dosage TEXT,
            frequency TEXT,
            date_prescribed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"✅ Table added to the CORRECT database: {os.path.abspath(db_path)}")

except Exception as e:
    print(f"❌ Error: {e}")