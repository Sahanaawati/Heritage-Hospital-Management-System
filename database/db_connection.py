import sqlite3
import os
import random
from datetime import datetime, timedelta

# This finds the folder where this script is saved
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'hospital.db')

def get_connection():
    """Creates a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row 
    return conn

def init_db():
    """Creates the necessary tables for our analysis."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            admission_date TEXT,
            diagnosis TEXT,
            billing_amount REAL
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Success: hospital.db created and patients table is ready!")

def populate_with_dummy_data():
    """Generates 100 fake patient records for analysis."""
    conn = get_connection()
    cursor = conn.cursor()
    
    names = ["Alice Smith", "Bob Jones", "Charlie Brown", "Diana Prince", "Ethan Hunt", "Fiona Gallagher", "George Miller", "Hannah Abbott"]
    diagnoses = ["Flu", "COVID-19", "Fracture", "Diabetes", "Hypertension", "Appendicitis", "Pneumonia"]
    genders = ["Male", "Female", "Other"]

    for _ in range(100):
        name = random.choice(names)
        age = random.randint(1, 90)
        gender = random.choice(genders)
        date = (datetime.now() - timedelta(days=random.randint(0, 30))).strftime('%Y-%m-%d')
        diag = random.choice(diagnoses)
        bill = round(random.uniform(100.0, 5000.0), 2)
        
        cursor.execute('''
            INSERT INTO patients (name, age, gender, admission_date, diagnosis, billing_amount)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, age, gender, date, diag, bill))
    
    conn.commit()
    conn.close()
    print("Success: 100 dummy patient records inserted!")

if __name__ == "__main__":
    init_db()
    populate_with_dummy_data()