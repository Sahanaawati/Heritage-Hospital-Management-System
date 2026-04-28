import pickle
import os
import sqlite3
from flask import (
    Blueprint, render_template, request,
    jsonify, redirect, url_for, session, flash
)

triage_bp = Blueprint('triage', __name__)

# Config for UI Display
SEVERITY_META = {
    1: {"label": "Routine",  "color": "#27ae60", "icon": "✓", "action": "Schedule regular appointment."},
    2: {"label": "Low",      "color": "#2980b9", "icon": "ℹ", "action": "See doctor within 48 hours."},
    3: {"label": "Moderate", "color": "#f39c12", "icon": "⚠", "action": "Seek attention today."},
    4: {"label": "High",     "color": "#e67e22", "icon": "!!", "action": "Urgent care required."},
    5: {"label": "Critical", "color": "#c0392b", "icon": "🚨", "action": "EMERGENCY — Immediate!"},
}

DEPT_MAP = {
    "chest": "Cardiology", "heart": "Cardiology", "breath": "Pulmonology",
    "head": "Neurology", "child": "Pediatrics", "skin": "Dermatology",
    "bone": "Orthopedics", "eye": "Ophthalmology", "tooth": "Dental",
    "stomach": "Gastroenterology", "pregnancy": "Gynecology", "kidney": "Urology"
}

# ================= HELPER FUNCTIONS =================

def get_db_path():
    base = os.path.dirname(os.path.abspath(__file__))
    # Adjusting path to match your structure: web_app/../database/hospital.db
    db_path = os.path.normpath(os.path.join(base, '..', 'database', 'hospital.db'))
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    return db_path

def get_pipeline():
    # Looks for pkl in the root folder
    model_path = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'triage_pipeline.pkl'))
    if os.path.exists(model_path):
        with open(model_path, 'rb') as f:
            return pickle.load(f)
    return None

def suggest_department(symptom_text):
    lower = symptom_text.lower()
    for keyword, dept in DEPT_MAP.items():
        if keyword in lower:
            return dept
    return "General Medicine"

def ensure_triage_table():
    with sqlite3.connect(get_db_path()) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS triage_queue (
                triage_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_name TEXT NOT NULL,
                age INTEGER,
                gender TEXT,
                symptoms TEXT NOT NULL,
                severity INTEGER NOT NULL,
                department TEXT,
                status TEXT DEFAULT "Waiting",
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')

# ================= ROUTES =================

@triage_bp.route('/triage')
def triage_form():
    if 'user' not in session: return redirect(url_for('login'))
    ensure_triage_table()
    return render_template('triage.html')

@triage_bp.route('/triage/predict', methods=['POST'])
def triage_predict():
    data = request.get_json(force=True)
    symptoms = (data.get('symptoms') or '').strip()
    pipeline = get_pipeline()
    
    # Use ML if available, else fallback to 1
    severity = int(pipeline.predict([symptoms])[0]) if pipeline else 1
    meta = SEVERITY_META.get(severity, SEVERITY_META[1])
    
    return jsonify({
        "severity": severity,
        "label": meta["label"],
        "color": meta["color"],
        "icon": meta["icon"],
        "action": meta["action"],
        "department": suggest_department(symptoms)
    })

@triage_bp.route('/triage/submit', methods=['POST'])
def triage_submit():
    ensure_triage_table()
    name = request.form.get('patient_name')
    symptoms = request.form.get('symptoms')
    
    with sqlite3.connect(get_db_path()) as conn:
        conn.execute(
            'INSERT INTO triage_queue (patient_name, age, gender, symptoms, severity, department) VALUES (?,?,?,?,?,?)',
            (name, request.form.get('age'), request.form.get('gender'), 
             symptoms, request.form.get('severity'), request.form.get('department'))
        )
    flash(f"Patient {name} added to queue", "success")
    return redirect(url_for('triage.triage_queue'))

@triage_bp.route('/triage/queue')
def triage_queue():
    ensure_triage_table()
    with sqlite3.connect(get_db_path()) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute('SELECT * FROM triage_queue WHERE status="Waiting" ORDER BY severity DESC').fetchall()
        queue = [dict(r) for r in rows]
    
    for item in queue:
        item['meta'] = SEVERITY_META.get(item['severity'], SEVERITY_META[1])
        
    return render_template('triage_queue.html', queue=queue)