from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
from services.scheduler_service import analyze_schedule
from db import init_db, save_analysis, get_history

app = Flask(__name__)
# Global CORS Enforcement
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

# --- FAULT-TOLERANT FULL-STACK HANDSHAKING (v7.0) ---
# Ensuring absolute path guards for self-healing across environments.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'burnout_model.pkl')

print(f"\n[SYSTEM-HANDSHAKE] Starting v7.0 Production Layer...")
init_db()

model = None
try:
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print(f"[SYSTEM-HANDSHAKE] Neural weights synchronized from: {MODEL_PATH}")
    else:
        print(f"[SYSTEM-HANDSHAKE] WARNING: Predictive model missing at {MODEL_PATH}")
except Exception as e:
    print(f"[SYSTEM-HANDSHAKE] CORE FAILURE: Model loading error: {e}")

def calculate_temporal_risk(schedule, base_risk):
    # Normalized for the 0-10 scale
    trend = []
    for hour in range(8, 23):
        time_str = f"{hour:02d}:00"
        density_count = 0
        for task in schedule:
            try:
                t_start = datetime.strptime(task['start'], "%H:%M").time()
                t_end = datetime.strptime(task['end'], "%H:%M").time()
                curr_time = datetime.strptime(time_str, "%H:%M").time()
                if t_start <= curr_time <= t_end:
                    density_count += 1
            except: continue
        
        if density_count >= 3: multiplier = 1.4
        elif density_count == 2: multiplier = 1.2
        elif density_count == 1: multiplier = 1.05
        else: multiplier = 0.8
            
        hourly_risk = min(10.0, round(base_risk * multiplier, 1))
        trend.append({"time": time_str, "risk": hourly_risk})
    return trend

@app.route('/api/analyze', methods=['POST'])
def analyze():
    try:
        data = request.json
        if not data: return jsonify({"error": "No data received"}), 400
        schedule = data.get('schedule', [])

        # 1. RAW INPUTS (Scaling as per User Manual Edits)
        raw_workload = float(data.get('workload', 45))
        raw_support = float(data.get('social_support', 5))
        raw_wlb = float(data.get('wlb', 5))
        
        # 2. UPDATED SENSITIVE NORMALIZATION
        # Range 30-55 for workload
        norm_workload = (raw_workload - 30.0) / (55.0 - 30.0)
        norm_workload = max(0.0, min(1.0, norm_workload)) 

        # Inverting resources: (10 - val) / 9.0
        norm_support = (10.0 - raw_support) / 9.0 
        norm_wlb = (10.0 - raw_wlb) / 9.0

        features = {
            'workload': norm_workload,
            'social_support': norm_support,
            'wlb': norm_wlb
        }
        
        if not schedule:
            return jsonify({"error": "No schedule provided"}), 400
            
        # 3. PREDICT & SCALE (0-10 Scale)
        risk_score = 0
        risk_level = "Healthy"
        intervention_reason = None
        
        if model:
            # Reconstruct DataFrame for model consistency if needed, 
            # but model expects [Workload, Social_Support, WLB] vector usually.
            # Aligning with previous logic: [norm_workload, norm_support, norm_wlb]
            input_df = pd.DataFrame([features])
            risk_prob = model.predict_proba(input_df)[0][1]
            risk_score = round(risk_prob * 10, 1)
            
            # Real-world thresholds
            if risk_score >= 5.5: risk_level = "High"
            elif risk_score >= 5.0: risk_level = "Moderate"
            else: risk_level = "Healthy"
        else:
            risk_score = 5.0 # Fallback demo score

        # 4. TEMPORAL TRENDS
        trend_data = calculate_temporal_risk(schedule, risk_score)

        # 5. SAVE & INTERVENE
        save_analysis(raw_workload, raw_support, raw_wlb, risk_score, risk_level)
        
        modified_schedule = schedule
        optimization_triggered = False
        
        # Trigger optimization for Moderate and High
        if risk_level in ["Moderate", "High"]:
            # Passing features for intervention logic
            modified_schedule, intervention_reason = analyze_schedule(schedule, features)
            optimization_triggered = True
            
        return jsonify({
            "original": schedule, 
            "modified": modified_schedule,
            "burnout_risk": {
                "score": risk_score, 
                "level": risk_level, 
                "reason": intervention_reason,
                "trend": trend_data, 
                "features": {"workload": raw_workload, "social_support": raw_support, "wlb": raw_wlb}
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

