from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import numpy as np
import os
from services.scheduler_service import analyze_schedule
from db import init_db, save_analysis, get_history

app = Flask(__name__)
CORS(app)

# Initialize database
init_db()

# Load the burnout model
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'burnout_model.pkl')
model = None
try:
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print(f"Model loaded successfully from {MODEL_PATH}")
    else:
        print(f"Warning: Model not found at {MODEL_PATH}")
except Exception as e:
    print(f"Error loading model: {e}")

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "model_loaded": model is not None,
        "message": "Proactive Burnout Prevention System API is running"
    }), 200

@app.route('/api/analyze', methods=['POST'])
def analyze():
    try:
        data = request.json
        schedule = data.get('schedule', [])
        
        # 1. RAW INPUTS
        raw_workload = data.get('workload', 45)
        raw_support = data.get('social_support', 5)
        raw_wlb = data.get('wlb', 5)
        
        # 2. UPDATED SENSITIVE NORMALIZATION
        # Tightening the workload range to 30-55 so 55+ hrs carries maximum weight
        norm_workload = (raw_workload - 30.0) / (55.0 - 30.0)
        norm_workload = max(0.0, min(1.0, norm_workload)) 

        # Inverting metrics correctly: (10 - value) / 9.0 ensures 
        # that a low value (like 2) results in a high risk factor (0.88)
        norm_support = (10.0 - raw_support) / 9.0 
        norm_wlb = (10.0 - raw_wlb) / 9.0

        features = {
            'workload': norm_workload,
            'social_support': norm_support,
            'wlb': norm_wlb
        }
        
        if not schedule:
            return jsonify({"error": "No schedule provided"}), 400
            
        # 3. PREDICT & SCALE (0-10)
        risk_score = 0
        risk_level = "Healthy"
        intervention_reason = None
        
        if model:
            input_df = pd.DataFrame([features])
            risk_prob = model.predict_proba(input_df)[0][1]
            
            # Convert probability to 0-10 scale
            # Using round(x, 1) for professional dashboard display
            risk_score = round(risk_prob * 10, 1)
            
            # --- UPDATED REALISTIC THRESHOLDS ---
            if risk_score >= 5.5:
                risk_level = "High"     # The "Risky" Zone (Triggers Intervention)
            elif risk_score >= 5.0:
                risk_level = "Moderate" # The "Warning" Zone
            else:
                risk_level = "Healthy"
        
        # 4. SAVE & INTERVENE
        save_analysis(raw_workload, raw_support, raw_wlb, risk_score, risk_level)
        
        modified_schedule = schedule
        optimization_triggered = False
        
        # Trigger optimization for Moderate (5.0) and High (5.5+)
        if risk_level in ["Moderate", "High"]:
            modified_schedule, intervention_reason = analyze_schedule(schedule, features)
            optimization_triggered = True
            
        return jsonify({
            "original": schedule,
            "modified": modified_schedule,
            "burnout_risk": {
                "score": risk_score,
                "level": risk_level,
                "reason": intervention_reason,
                "features": {
                    "workload": raw_workload,
                    "social_support": raw_support,
                    "wlb": raw_wlb
                }
            },
            "optimization_triggered": optimization_triggered
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/history', methods=['GET'])
def history():
    try:
        days = request.args.get('days', 7, type=int)
        data = get_history(days)
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
if __name__ == "__main__":
    app.run(debug=False, use_reloader=False, port=5000)