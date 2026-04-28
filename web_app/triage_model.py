import pickle
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

TRAINING_DATA = [
    # SEVERITY 1 – Routine
    ("mild headache occasional", 1),
    ("runny nose sneezing", 1),
    ("minor cut small wound", 1),
    ("dry skin itching mild", 1),
    ("sore throat mild no fever", 1),
    ("fatigue tiredness general", 1),
    ("mild back pain", 1),
    ("common cold cough runny nose", 1),
    ("acne pimples skin", 1),
    ("mild stomach ache cramps", 1),
    ("eye strain headache screen", 1),
    ("mild allergy sneezing watery eyes", 1),
    ("constipation mild", 1),
    ("indigestion mild heartburn", 1),
    ("muscle soreness exercise", 1),

    # SEVERITY 2 – Low-Moderate
    ("persistent cough two weeks", 2),
    ("fever 100 degrees mild", 2),
    ("sprained ankle swelling", 2),
    ("moderate headache nausea", 2),
    ("skin rash spreading", 2),
    ("ear pain earache", 2),
    ("urinary tract infection burning", 2),
    ("mild asthma wheeze", 2),
    ("joint pain stiffness", 2),
    ("diarrhea vomiting 24 hours", 2),
    ("toothache dental pain", 2),
    ("blurred vision mild", 2),
    ("anxiety stress mild", 2),
    ("migraine recurring", 2),
    ("nosebleed frequent", 2),

    # SEVERITY 3 – Moderate
    ("high fever 103 degrees chills", 3),
    ("severe abdominal pain", 3),
    ("breathing difficulty mild shortness breath", 3),
    ("persistent vomiting dehydration", 3),
    ("severe migraine vomiting", 3),
    ("chest pain mild exertion", 3),
    ("blood in urine", 3),
    ("severe allergic reaction hives", 3),
    ("broken bone fracture", 3),
    ("severe back pain radiating leg", 3),
    ("palpitations irregular heartbeat", 3),
    ("fainting dizziness repeated", 3),
    ("severe infection wound pus", 3),
    ("kidney stone pain severe", 3),
    ("appendix pain right side", 3),

    # SEVERITY 4 – High
    ("chest pain pressure left arm", 4),
    ("difficulty breathing cannot speak full sentence", 4),
    ("severe allergic reaction face swelling", 4),
    ("high fever seizure", 4),
    ("sudden severe headache worst ever", 4),
    ("blood vomiting hematemesis", 4),
    ("severe burn large area", 4),
    ("overdose medication", 4),
    ("unconscious briefly syncope", 4),
    ("diabetic emergency blood sugar very high", 4),
    ("stroke symptoms face drooping arm weak", 4),
    ("severe asthma attack inhaler not working", 4),
    ("sepsis high fever rapid heart", 4),
    ("deep wound bleeding uncontrolled", 4),
    ("anaphylaxis epinephrine", 4),

    # SEVERITY 5 – Critical
    ("heart attack crushing chest pain sweating", 5),
    ("stopped breathing not breathing", 5),
    ("massive bleeding uncontrollable hemorrhage", 5),
    ("unconscious unresponsive", 5),
    ("stroke cannot speak paralysis", 5),
    ("severe head trauma injury accident", 5),
    ("cardiac arrest no pulse", 5),
    ("anaphylactic shock throat closing", 5),
    ("gunshot stab wound", 5),
    ("severe burn face airway", 5),
    ("drowning near drowning", 5),
    ("suicidal self harm immediate", 5),
    ("eclampsia seizure pregnancy", 5),
    ("aortic dissection tearing chest back pain", 5),
    ("respiratory failure oxygen dropping", 5),
]

texts  = [d[0] for d in TRAINING_DATA]
labels = [d[1] for d in TRAINING_DATA]

X_train, X_test, y_train, y_test = train_test_split(
    texts, labels, test_size=0.2, random_state=42, stratify=labels
)

pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(ngram_range=(1, 2), max_features=2000, sublinear_tf=True)),
    ('clf',   LogisticRegression(max_iter=1000, C=5.0, class_weight='balanced')),
])

pipeline.fit(X_train, y_train)

print("=== Triage Model Training Report ===")
preds = pipeline.predict(X_test)
print(classification_report(y_test, preds))

with open("web_app/triage_pipeline.pkl", "wb") as f:
    pickle.dump(pipeline, f)

print("✅ Saved: web_app/triage_pipeline.pkl")