Heritage Hospital Management System (HMS) 🏥
A full-stack, data-driven Healthcare Management platform that leverages Machine Learning to optimize patient intake and prioritize clinical care.

🌟 Key Features
🧠 AI-Powered Triage Engine: Integrates a scikit-learn pipeline (triage_pipeline.pkl) to perform real-time classification of patient symptoms into 5 levels of clinical urgency.

🩺 Smart Department Routing: Uses Natural Language Processing (NLP) heuristics to map symptoms to specialized departments like Cardiology, Neurology, and Pediatrics.

📋 Dynamic Priority Queue: A live-sorting dashboard that ensures "Critical" and "High" severity patients are surfaced to medical staff immediately, reducing wait times for emergency cases.

🔐 Secure RBAC System: Role-Based Access Control allowing secure data partitioning between Admins, Doctors, and Patients.

📊 Interactive Analytics: Uses Plotly.js to render real-time hospital statistics, including patient distribution and severity trends.

🏗️ Technical Architecture
The system is designed with a modular approach, separating the ML inference logic from the web routing.

Backend: Flask (Python 3.13)

Machine Learning: Scikit-Learn (Random Forest Classifier Pipeline)

Database: SQLite3 (Relational schema with foreign key constraints)

Frontend: Jinja2 Templates, HTML5, CSS3 (Modern Responsive UI)

📁 Project Structure
Heritage-Hospital-Management-System/
├── database/               # SQLite database storage (hospital.db)
├── data/                   # Raw and processed patient record CSVs
├── templates/              # Jinja2 HTML templates (The Frontend)
│   ├── dashboard.html      # Main analytics view
│   ├── triage.html         # AI symptom input form
│   └── triage_queue.html   # Live priority list
├── web_app/                # Core Application Logic
│   ├── app.py              # Flask Server Entry Point
│   ├── routes.py           # User & Patient management
│   └── triage_routes.py    # AI Inference & ML Logic
├── triage_pipeline.pkl     # Pre-trained Machine Learning Model
├── requirements.txt        # Project dependencies
└── README.md               # Project documentation

🚀 Installation & Setup
Clone the Repository:
git clone https://github.com/Sahanaawati/Heritage-Hospital-Management-System.git
cd Heritage-Hospital-Management-System

Environment Setup:
pip install -r requirements.txt

Launch the System:
python web_app/app.py

Access Localhost:
Navigate to http://127.0.0.1:5000 in your browser.

👩‍⚕️ Lead Developer
Sahana Awati Specialized in Healthcare AI & Full-Stack Development