import sqlite3
import os

# Path to your actual database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Note: Since your terminal shows you are in the root folder, 
# we check if the DB is in '../database/' or just 'database/'
DB_PATH = os.path.join(BASE_DIR, 'database/hospital.db')
if not os.path.exists(DB_PATH):
    DB_PATH = os.path.join(BASE_DIR, '../database/hospital.db')

def add_test_data():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # 1. Add a Doctor 
        # (We only use 'name' to avoid the column error for now)
        cursor.execute("INSERT INTO doctors (name) VALUES ('Dr. Smith')")
        doc_id = cursor.lastrowid

        # 2. Add a Patient
        cursor.execute("INSERT INTO patients (name, age, gender, diagnosis, billing_amount, mobile) VALUES (?, ?, ?, ?, ?, ?)", 
                       ('John Doe', 30, 'Male', 'Checkup', 500.0, '9876543210'))
        pat_id = cursor.lastrowid

        # 3. Add the Appointment
        cursor.execute("INSERT INTO appointments (patient_id, doctor_id, app_date, app_time, status) VALUES (?, ?, ?, ?, ?)", 
                       (pat_id, doc_id, '2026-03-01', '10:00 AM', 'Scheduled'))

        conn.commit()
        conn.close()
        print(f"Success! Data added to: {DB_PATH}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    add_test_data()