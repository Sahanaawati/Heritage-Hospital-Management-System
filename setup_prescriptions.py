import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'database/hospital.db')
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Create the prescriptions table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS prescriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        medication_name TEXT,
        dosage TEXT,
        frequency TEXT,
        FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
    )
''')

conn.commit()
conn.close()
print("Prescription table created successfully!")