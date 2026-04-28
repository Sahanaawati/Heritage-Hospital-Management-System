from flask import Blueprint, render_template, request
import pickle
import os
import pandas as pd

triage = Blueprint('triage', __name__)

# 1. Load the ML Model
model_path = os.path.join(os.path.dirname(__file__), 'triage_pipeline.pkl')
with open(model_path, 'rb') as f:
    model = pickle.load(f)

# 2. Load the Medicine Dataset
# We use try/except in case the file name is slightly different or missing
try:
    csv_path = os.path.join(os.getcwd(), 'medicine_dataset.csv')
    medicine_df = pd.read_csv(csv_path)
    # Standardize column names to lowercase to avoid matching errors
    medicine_df.columns = [c.lower() for c in medicine_df.columns]
except Exception as e:
    print(f"Error loading CSV: {e}")
    medicine_df = None

@triage.route('/triage', methods=['GET', 'POST'])
def triage_page():
    result = None
    suggested_meds = None

    if request.method == 'POST':
        symptoms = request.form.get('symptoms')

        # ML prediction (Assuming it returns a disease name or category)
        prediction = model.predict([symptoms])[0]
        result = prediction

        # 3. Data Integration: Search the CSV for medicines related to the prediction
        if medicine_df is not None:
            # We search for the prediction string inside the 'reason' or 'description' columns
            # Note: Update 'reason' below to match your actual CSV column name (e.g., 'indication' or 'usage')
            search_col = 'reason' if 'reason' in medicine_df.columns else medicine_df.columns[1]
            
            matches = medicine_df[medicine_df[search_col].str.contains(str(prediction), case=False, na=False)]
            
            # Get the top 3 suggested medicines
            if not matches.empty:
                suggested_meds = matches[['drug_name', search_col]].head(3).to_dict(orient='records')

    return render_template('triage.html', result=result, meds=suggested_meds)