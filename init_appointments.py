import sqlite3
import os

# --- PATH SETUP ---
# This ensures the script finds your database folder correctly
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database/hospital.db')

def update_db():
    # Connect to the existing hospital database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print(f"Connecting to database at: {DB_PATH}")

    # 1. Create Doctors Table
    # Stores the list of available medical staff
    cursor.execute('''CREATE TABLE IF NOT EXISTS doctors (
                        doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        specialization TEXT)''')
    
    # 2. Create Appointments Table
    # This is a 'Linking Table' that connects Patients to Doctors
    cursor.execute('''CREATE TABLE IF NOT EXISTS appointments (
                        app_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        patient_id INTEGER,
                        doctor_id INTEGER,
                        app_date TEXT,
                        app_time TEXT,
                        status TEXT DEFAULT 'Scheduled',
                        FOREIGN KEY(patient_id) REFERENCES patients(patient_id),
                        FOREIGN KEY(doctor_id) REFERENCES doctors(doctor_id))''')
    
    # 3. Add Sample Doctors (Only if the table is empty)
    cursor.execute("SELECT COUNT(*) FROM doctors")
    if cursor.fetchone()[0] == 0:
        doctors_list = [
            ('Dr. Rajesh Sharma', 'Cardiology'),
            ('Dr. Anita Verma', 'Neurology'),
            ('Dr. Vikram Reddy', 'General Medicine'),
            ('Dr. Priya Iyer', 'Pediatrics')
        ]
        cursor.executemany("INSERT INTO doctors (name, specialization) VALUES (?,?)", doctors_list)
        print(f"Added {len(doctors_list)} doctors to the system.")

    conn.commit()
    conn.close()
    print("✅ Success: Database schema updated for Appointments and Doctors!")

if __name__ == "__main__":
    update_db()