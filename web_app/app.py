from flask import Flask, render_template, request, redirect, url_for, session, Response, flash
from fpdf import FPDF
import sqlite3
import os
import plotly.express as px
import plotly.utils
import json
import pandas as pd
import csv

# We define the BASE_DIR to ensure the ".." paths work regardless of how you run the script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, 
            template_folder=os.path.join(BASE_DIR, '../templates'), 
            static_folder=os.path.join(BASE_DIR, 'static'))

app.secret_key = 'hospital_secret_key'

from triage_routes import triage_bp
app.register_blueprint(triage_bp)

# Path setup
DB_PATH = os.path.join(BASE_DIR, '../database/hospital.db')
INR_RATE = 83.0

# --- HELPERS ---

def update_patient_csv(data_row):
    """Appends a single patient record to the CSV file."""
    csv_path = os.path.join(BASE_DIR, '../data/patient_records.csv')
    
    # Ensure data directory exists
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    
    # Check if we need to write headers (if file is empty)
    file_exists = os.path.isfile(csv_path) and os.path.getsize(csv_path) > 0
    
    with open(csv_path, mode='a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            # Header row
            writer.writerow(['Name', 'Age', 'Gender', 'Date', 'Diagnosis', 'Billing', 'Mobile'])
        writer.writerow(data_row)

def is_logged_in():
    return 'user' in session

def get_db_data():
    """Fetches all patients safely."""
    try:
        with sqlite3.connect(DB_PATH, timeout=10) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM patients ORDER BY patient_id DESC")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    except sqlite3.OperationalError:
        return []

def get_live_queue():
    """Fetches the patient currently in consultation and the next one waiting."""
    try:
        with sqlite3.connect(DB_PATH, timeout=10) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            # Current Patient
            cursor.execute('''SELECT p.name FROM appointments a JOIN patients p ON a.patient_id = p.patient_id 
                              WHERE a.status = 'In-Consultation' LIMIT 1''')
            current = cursor.fetchone()
            # Next Patient
            cursor.execute('''SELECT p.name FROM appointments a JOIN patients p ON a.patient_id = p.patient_id 
                              WHERE a.status = 'Arrived' ORDER BY a.app_time ASC LIMIT 1''')
            next_p = cursor.fetchone()
            return (current['name'] if current else "None", next_p['name'] if next_p else "None")
    except:
        return ("None", "None")

# --- AUTHENTICATION ROUTES ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        role = request.form.get('role')
        
        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return render_template('register.html')
        
        try:
            with sqlite3.connect(DB_PATH, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", 
                               (username, password, role))
                conn.commit()
            flash("Account created! Please login.", "success")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash("Username already taken!", "danger")
        except sqlite3.OperationalError:
            flash("Database busy. Try again.", "warning")
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        try:
            with sqlite3.connect(DB_PATH, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT username, role FROM users WHERE username = ? AND password = ?", 
                               (username, password))
                user = cursor.fetchone()
            
            if user:
                session['user'] = user[0]
                session['role'] = user[1]
                flash(f"Welcome back, {user[0]}!", "success")
                return redirect(url_for('dashboard'))
            else:
                flash("Invalid username or password.", "danger")
        except sqlite3.OperationalError:
            flash("Database is busy. Please try again in a moment.", "warning")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

# --- UPDATED MANAGEMENT ROUTE ---

@app.route('/')
@app.route('/dashboard')
def dashboard():
    if not is_logged_in():
        return redirect(url_for('login'))
        
    data = get_db_data()
    
    current_patient, next_patient = get_live_queue()
    
    today_date = pd.Timestamp.now().strftime('%Y-%m-%d')
    active_consultations = 0
    waiting_count = 0
    today_apps = 0

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM appointments WHERE app_date = ?", (today_date,))
            today_apps = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM appointments WHERE status = 'In-Consultation'")
            active_consultations = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM appointments WHERE status = 'Arrived'")
            waiting_count = cursor.fetchone()[0]
    except:
        pass

    if not data:
        return render_template('dashboard.html', patients=[], total_patients=0, 
                               avg_age=0, total_billing=0, rate=INR_RATE, today_apps=today_apps,
                               active_consultations=active_consultations, waiting_count=waiting_count,
                               current_patient=current_patient, next_patient=next_patient,
                               graphJSON=None, scatterJSON=None)

    df = pd.DataFrame(data)
    df['billing_amount'] = pd.to_numeric(df['billing_amount'], errors='coerce').fillna(0)
    df['age'] = pd.to_numeric(df['age'], errors='coerce').fillna(0)
    
    total_patients = len(df)
    avg_age = df['age'].mean() if not df.empty else 0
    total_billing_inr = df['billing_amount'].sum() * INR_RATE

    fig1 = px.bar(df['diagnosis'].value_counts().reset_index(), x='diagnosis', y='count', color='diagnosis', template='plotly_white')
    fig2 = px.scatter(df, x='age', y='billing_amount', color='diagnosis', template='plotly_white')

    return render_template('dashboard.html', 
                           patients=data, total_patients=total_patients, 
                           avg_age=round(avg_age, 1) if not pd.isna(avg_age) else 0, 
                           total_billing=total_billing_inr, 
                           rate=INR_RATE, today_apps=today_apps,
                           active_consultations=active_consultations, waiting_count=waiting_count,
                           current_patient=current_patient, next_patient=next_patient,
                           graphJSON=json.dumps(fig1, cls=plotly.utils.PlotlyJSONEncoder),
                           scatterJSON=json.dumps(fig2, cls=plotly.utils.PlotlyJSONEncoder))

# --- PATIENTS RECORDS ---

@app.route('/patients')
def patient_records():
    if not is_logged_in():
        return redirect(url_for('login'))
    
    if session.get('role') == 'Patient':
        flash("Unauthorized Access.", "danger")
        return redirect(url_for('dashboard'))
    
    search_query = request.args.get('search', '')
    
    try:
        with sqlite3.connect(DB_PATH, timeout=10) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            if search_query:
                cursor.execute("SELECT * FROM patients WHERE name LIKE ? OR mobile LIKE ? ORDER BY patient_id DESC", 
                               ('%' + search_query + '%', '%' + search_query + '%'))
            else:
                cursor.execute("SELECT * FROM patients ORDER BY patient_id DESC")
            rows = cursor.fetchall()
            data = [dict(row) for row in rows]
            return render_template('patients.html', patients=data, rate=INR_RATE, search_query=search_query)
    except sqlite3.OperationalError:
        return render_template('patients.html', patients=[], rate=INR_RATE, search_query=search_query)

@app.route('/billing')
def billing_reports():
    # 🔐 Login check
    if not is_logged_in():
        return redirect(url_for('login'))

    # 🔐 Role-based access
    allowed_roles = ['Admin', 'Receptionist', 'Doctor']
    if session.get('role') not in allowed_roles:
        flash("Access Denied: You do not have permission to view billing reports.", "danger")
        return redirect(url_for('dashboard'))

    # 📊 Fetch data
    raw_data = get_db_data()

    clean_patients = []
    total_usd = 0.0

    for p in raw_data:
        patient = dict(p)

        # ✅ Safe billing conversion
        try:
            amount = float(patient.get('billing_amount') or 0)
        except ValueError:
            amount = 0.0

        patient['billing_amount'] = amount
        total_usd += amount

        clean_patients.append(patient)

    # 💱 Convert USD → INR
    total_inr = round(total_usd * INR_RATE, 2)

    return render_template(
        'billing.html',
        patients=clean_patients,
        total=total_inr,
        rate=INR_RATE
    )
    
@app.route('/add_patient', methods=['POST'])
def add_patient():
    if not is_logged_in(): return redirect(url_for('login'))
    
    name = request.form.get('name')
    age = request.form.get('age')
    gender = request.form.get('gender')
    diagnosis = request.form.get('diagnosis')
    billing = request.form.get('billing')
    mobile = request.form.get('mobile')
    date = pd.Timestamp.now().strftime('%Y-%m-%d')

    try:
        with sqlite3.connect(DB_PATH, timeout=10) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT user_id FROM users WHERE username = ?", (session['user'],))
            u_info = cursor.fetchone()
            u_id = u_info[0] if u_info else None

            cursor.execute('''INSERT INTO patients (name, age, gender, admission_date, diagnosis, billing_amount, mobile, user_id) 
                              VALUES (?,?,?,?,?,?,?,?)''', (name, age, gender, date, diagnosis, billing, mobile, u_id))
            conn.commit()
        
        update_patient_csv([name, age, gender, date, diagnosis, billing, mobile])
        flash(f"Patient record for {name} created!", "success")
    except Exception as e:
        flash(f"Error: {str(e)}", "danger")

    return redirect(url_for('dashboard'))

# --- APPOINTMENT SYSTEM ROUTES ---

@app.route('/appointments')
def view_appointments():
    if not is_logged_in(): return redirect(url_for('login'))
    
    try:
        with sqlite3.connect(DB_PATH, timeout=10) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT a.app_id, p.name as patient_name, d.name as doctor_name, a.app_date, a.app_time, a.status
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                JOIN doctors d ON a.doctor_id = d.doctor_id
                ORDER BY a.app_date ASC, a.app_time ASC
            ''')
            apps = [dict(row) for row in cursor.fetchall()]
            
            cursor.execute("SELECT * FROM doctors")
            docs = [dict(row) for row in cursor.fetchall()]
            
            cursor.execute("SELECT * FROM patients")
            pts = [dict(row) for row in cursor.fetchall()]
            
        return render_template('appointments.html', appointments=apps, doctors=docs, patients=pts)
    except sqlite3.OperationalError:
        flash("Database busy. Please refresh.", "warning")
        return redirect(url_for('dashboard'))

@app.route('/book_appointment', methods=['POST'])
def book_appointment():
    if not is_logged_in(): return redirect(url_for('login'))
    
    if session.get('role') == 'Patient':
        dept = request.form.get('dept')
        app_date = request.form.get('app_date')
        
        try:
            with sqlite3.connect(DB_PATH, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT user_id FROM users WHERE username = ?", (session['user'],))
                u_row = cursor.fetchone()
                
                if u_row:
                    cursor.execute("SELECT patient_id FROM patients WHERE user_id = ?", (u_row[0],))
                    patient = cursor.fetchone()
                    
                    if patient:
                        cursor.execute("SELECT doctor_id FROM doctors WHERE department = ? LIMIT 1", (dept,))
                        doctor = cursor.fetchone()
                        d_id = doctor[0] if doctor else 1 
                        
                        cursor.execute("INSERT INTO appointments (patient_id, doctor_id, app_date, app_time, status) VALUES (?,?,?,?,?)",
                                       (patient[0], d_id, app_date, '10:00 AM', 'Scheduled'))
                        conn.commit()
                        flash("Appointment requested successfully!", "success")
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
    
    else:
        p_name = request.form.get('manual_patient_name')
        d_name = request.form.get('manual_doctor_name')
        date = request.form.get('app_date')
        time = request.form.get('app_time')
        
        try:
            with sqlite3.connect(DB_PATH, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT patient_id FROM patients WHERE name = ?", (p_name,))
                p_row = cursor.fetchone()
                p_id = p_row[0] if p_row else cursor.execute("INSERT INTO patients (name) VALUES (?)", (p_name,)).lastrowid

                cursor.execute("SELECT doctor_id FROM doctors WHERE name = ?", (d_name,))
                d_row = cursor.fetchone()
                d_id = d_row[0] if d_row else cursor.execute("INSERT INTO doctors (name) VALUES (?)", (d_name,)).lastrowid

                cursor.execute("INSERT INTO appointments (patient_id, doctor_id, app_date, app_time, status) VALUES (?,?,?,?,?)",
                               (p_id, d_id, date, time, 'Scheduled'))
                conn.commit()
            flash(f"Appointment booked for {p_name}!", "success")
        except Exception as e:
            flash(f"Database Error: {str(e)}", "danger")
        
    return redirect(url_for('dashboard' if session.get('role') == 'Patient' else 'view_appointments'))

@app.route('/update_appointment_status/<int:app_id>/<string:new_status>')
def update_appointment_status(app_id, new_status):
    if not is_logged_in(): return redirect(url_for('login'))
    
    role = session.get('role')
    if new_status == 'Arrived' and role not in ['Admin', 'Receptionist']:
        flash("Unauthorized status update.", "danger")
    else:
        try:
            with sqlite3.connect(DB_PATH, timeout=10) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE appointments SET status = ? WHERE app_id = ?", (new_status, app_id))
                conn.commit()
            flash(f"Status updated to {new_status}.", "success")
        except:
            flash("Database error.", "danger")
            
    return redirect(url_for('view_appointments'))

@app.route('/update_doctor_status/<int:doctor_id>/<string:status>')
def update_doctor_status(doctor_id, status):
    if session.get('role') not in ['Admin', 'Doctor']:
        flash("Unauthorized", "danger")
        return redirect(url_for('dashboard'))
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE doctors SET work_status = ? WHERE doctor_id = ?", (status, doctor_id))
        conn.commit()
    flash(f"Doctor status updated to {status}", "info")
    return redirect(url_for('view_appointments'))

# --- PRESCRIPTION & DELETE ---

@app.route('/add_prescription/<int:patient_id>', methods=['POST'])
def add_prescription(patient_id):
    if not is_logged_in(): return redirect(url_for('login'))
    
    med = request.form.get('medication')
    dose = request.form.get('dosage')
    freq = request.form.get('frequency')

    with sqlite3.connect(DB_PATH, timeout=10) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO prescriptions (patient_id, medication_name, dosage, frequency) VALUES (?, ?, ?, ?)",
                       (patient_id, med, dose, freq))
        conn.commit()
    
    flash("Prescription added.", "success")
    return redirect(url_for('dashboard'))

# --- UPDATED DELETE ROUTE ---
@app.route('/delete/<int:patient_id>')
def delete_patient(patient_id):
    if not is_logged_in(): 
        return redirect(url_for('login'))
    
    allowed_roles = ['Admin', 'Doctor', 'Receptionist']
    if session.get('role') not in allowed_roles:
        flash("Access Denied: You do not have permission to delete records.", "danger")
        return redirect(url_for('dashboard'))

    try:
        with sqlite3.connect(DB_PATH, timeout=10) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM patients WHERE patient_id = ?", (patient_id,))
            cursor.execute("DELETE FROM appointments WHERE patient_id = ?", (patient_id,))
            conn.commit()
        flash("Record successfully deleted.", "info")
    except Exception as e:
        flash(f"Error deleting record: {str(e)}", "danger")
    
    return redirect(url_for('dashboard'))

# --- PDF GENERATION ---

@app.route('/download_invoice/<int:patient_id>')
def download_invoice(patient_id):
    if not is_logged_in(): return redirect(url_for('login'))
    
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients WHERE patient_id = ?", (patient_id,))
        row = cursor.fetchone() # Get the database row

    if not row: return "Patient Record Not Found", 404

    # --- ADD THIS LINE TO FIX THE ERROR ---
    p = dict(row) 
    # --------------------------------------

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 20)
    pdf.cell(0, 15, "HMS INDIA - MEDICAL INVOICE", ln=True, align='C')
    pdf.ln(10)
    
    pdf.set_fill_color(230, 230, 230)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(80, 10, "Field", 1, 0, 'L', True)
    pdf.cell(110, 10, "Patient Information", 1, 1, 'L', True)
    
    pdf.set_font("Arial", '', 11)
    
    billing_amt = float(p['billing_amount']) if p['billing_amount'] else 0.0
    
    rows = [
        ("Invoice ID", f"INV-2024-{p['patient_id']}"),
        ("Patient Name", p['name']),
        ("Mobile Number", p.get('mobile', 'N/A')), # This will now work!
        ("Diagnosis", p['diagnosis']),
        ("Fees (INR)", f"Rs. {billing_amt * INR_RATE:,.2f}")
    ]
    
    for field, value in rows:
        pdf.cell(80, 10, field, 1)
        pdf.cell(110, 10, str(value), 1, 1)

    response = Response(pdf.output(dest='S').encode('latin-1'))
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=Invoice_{p["name"]}.pdf'
    return response

# --- DATABASE INITIALIZER ---
def fix_database():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                          (user_id INTEGER PRIMARY KEY AUTOINCREMENT, 
                           username TEXT UNIQUE, password TEXT, role TEXT)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS patients 
                          (patient_id INTEGER PRIMARY KEY AUTOINCREMENT, 
                           name TEXT, age INTEGER, gender TEXT, 
                           admission_date TEXT, diagnosis TEXT, 
                           billing_amount REAL, mobile TEXT, user_id INTEGER)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS appointments 
                          (app_id INTEGER PRIMARY KEY AUTOINCREMENT, 
                           patient_id INTEGER, doctor_id INTEGER, 
                           app_date TEXT, app_time TEXT, status TEXT)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS doctors 
                          (doctor_id INTEGER PRIMARY KEY AUTOINCREMENT, 
                           name TEXT, department TEXT, work_status TEXT DEFAULT 'Available')''')
        
        cursor.execute("PRAGMA table_info(patients)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'mobile' not in columns:
            cursor.execute("ALTER TABLE patients ADD COLUMN mobile TEXT")
        if 'user_id' not in columns:
            cursor.execute("ALTER TABLE patients ADD COLUMN user_id INTEGER")

        cursor.execute("PRAGMA table_info(doctors)")
        doc_cols = [c[1] for c in cursor.fetchall()]
        if 'work_status' not in doc_cols:
            cursor.execute("ALTER TABLE doctors ADD COLUMN work_status TEXT DEFAULT 'Available'")
            
        conn.commit()

# --- CHATBOT LOGIC ---
@app.route('/get_bot_response')
def get_bot_response():
    # Capture raw message for keyword checking and title case for department matching
    user_msg_raw = request.args.get('msg').strip()
    user_msg_title = user_msg_raw.title()
    msg_lower = user_msg_raw.lower()
    
    # --- 1. BILLING SPECIFIC YES ---
    # This prevents billing "Yes" from being confused with doctor "Yes"
    if msg_lower == "yes, speak to billing":
        return ("📞 <b>Connecting to Billing...</b><br>"
                "A representative will be with you shortly to discuss your statement. "
                "Is there anything else I can help you with?")

    # --- 2. YES / CONFIRMATION LOGIC (Doctor Booking) ---
    if msg_lower in ["yes", "confirm appointment", "confirm booking"]:
        return ("✅ <b>Booking Confirmed!</b><br><br>"
                "To finalize your appointment, please visit the <b>Main Reception Desk</b> on the Ground Floor "
                "15 minutes before the scheduled time to collect your token.<br><br>"
                "Is there anything else I can help you with today?")

    # --- 3. THANK YOU / CLOSING LOGIC ---
    if msg_lower in ["thank you", "thanks", "done", "no thanks"]:
        return "You're very welcome! Stay healthy. Feel free to reach out if you need anything else. 👋"

    # --- 4. EMERGENCY LOGIC ---
    if "emergency" in msg_lower:
        return ("🚨 <b>EMERGENCY SERVICES</b><br>"
                "Our ER is open 24/7. <br>"
                "<b>Ambulance:</b> +1 (555) 911-0000<br>"
                "<b>Location:</b> Ground Floor, East Wing.<br>"
                "Please do not wait—contact us immediately for urgent care.")

    # --- 5. BILLING LOGIC ---
    if "billing" in msg_lower:
        return ("💰 <b>BILLING & INSURANCE</b><br>"
                "You can view your current balance or pay online. <br>"
                "• Ground Floor Counter: 8 AM - 6 PM<br>"
                "• Online Portal: 24/7<br>"
                "Would you like to speak with a billing representative?")

    # --- 6. BOOK APPOINTMENT LOGIC ---
    if "book appointment" in msg_lower:
        return ("📅 <b>APPOINTMENT BOOKING</b><br>"
                "To book, please first <b>select or type a department</b> from our list. "
                "Once you pick a department, I will show you available doctors.")

    # --- 7. EXISTING DOCTOR LOGIC ---
    doctors = {
        "Cardiology": {"name": "Dr. Alice Smith", "status": "Available", "time": "9 AM - 1 PM"},
        "Pediatrics": {"name": "Dr. Bob Wilson", "status": "On Break", "time": "Returns at 2 PM"},
        "Neurology": {"name": "Dr. Clara Rose", "status": "Available", "time": "10 AM - 4 PM"},
        "Orthopedics": {"name": "Dr. David Gant", "status": "In Surgery", "time": "Available after 3:30 PM"},
        "Dermatology": {"name": "Dr. Elena Vance", "status": "Available", "time": "Full Day"},
        "Gynecology": {"name": "Dr. Fiona May", "status": "Available", "time": "9 AM - 5 PM"},
        "Ophthalmology": {"name": "Dr. George Lane", "status": "Available", "time": "11 AM - 3 PM"},
        "Dental": {"name": "Dr. Hannah Moore", "status": "Available", "time": "8 AM - 12 PM"},
        "Oncology": {"name": "Dr. Ian Wright", "status": "In Meeting", "time": "Available tomorrow"},
        "General Medicine": {"name": "Dr. Julia Hart", "status": "Available", "time": "24/7"}
    }

    if user_msg_title in doctors:
        doc = doctors[user_msg_title]
        return (f"👨‍⚕️ In <b>{user_msg_title}</b>, {doc['name']} is {doc['status']}.<br>"
                f"⏰ Shift: {doc['time']}.<br><br>"
                f"Would you like to book?")

    if "doctor" in msg_lower or "find" in msg_lower:
        return "I can help with that. Which department are you looking for? (You can type it or select from the list)."

    # --- 8. FIXED FALLBACK ---
    return ("I'm sorry, I don't recognize that request. <br><br>"
            "Please select <b>Emergency</b>, <b>Billing</b>, or <b>Find a Doctor</b> to continue.")

if __name__ == '__main__':
    # Force the path to be absolute so it doesn't fail based on current directory
    print(f"Database located at: {DB_PATH}")
    fix_database()
    app.run(debug=True, port=5000)