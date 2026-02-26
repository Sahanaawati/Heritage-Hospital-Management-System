import sqlite3
import os

# --- PATH SETUP ---
# This looks for the database folder one level up from the 'web_app' folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, '../database')
DB_PATH = os.path.join(DB_DIR, 'hospital.db')

def init_db():
    # 1. Create the 'database' folder if it doesn't exist
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
        print(f"Created directory: {DB_DIR}")

    # 2. Connect to the database (creates hospital.db if missing)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Building tables...")

    # --- TABLE: USERS ---
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL)''')

    # --- TABLE: PATIENTS ---
    cursor.execute('''CREATE TABLE IF NOT EXISTS patients (
        patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        admission_date TEXT,
        diagnosis TEXT,
        billing_amount REAL)''')

    # --- TABLE: DOCTORS ---
    cursor.execute('''CREATE TABLE IF NOT EXISTS doctors (
        doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        specialization TEXT NOT NULL)''')

    # --- TABLE: APPOINTMENTS ---
    cursor.execute('''CREATE TABLE IF NOT EXISTS appointments (
        app_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        doctor_id INTEGER,
        app_date TEXT,
        app_time TEXT,
        status TEXT DEFAULT 'Scheduled',
        FOREIGN KEY (patient_id) REFERENCES patients (patient_id),
        FOREIGN KEY (doctor_id) REFERENCES doctors (doctor_id))''')

    # --- TABLE: PRESCRIPTIONS ---
    cursor.execute('''CREATE TABLE IF NOT EXISTS prescriptions (
        pres_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        medication_name TEXT,
        dosage TEXT,
        frequency TEXT,
        FOREIGN KEY (patient_id) REFERENCES patients (patient_id))''')

    # --- SEED DATA: ADD SAMPLE DOCTORS ---
    # We check if the table is empty first so we don't add them every time you run this
    cursor.execute("SELECT COUNT(*) FROM doctors")
    if cursor.fetchone()[0] == 0:
        sample_doctors = [
            ('Dr. Rajesh Kumar', 'Cardiology'),
            ('Dr. Anita Desai', 'Pediatrics'),
            ('Dr. Vikram Seth', 'Neurology')
        ]
        cursor.executemany("INSERT INTO doctors (name, specialization) VALUES (?, ?)", sample_doctors)
        print("Sample doctors added.")

    conn.commit()
    conn.close()
    print(f"Database successfully initialized at: {DB_PATH}")

if __name__ == "__main__":
    init_db()