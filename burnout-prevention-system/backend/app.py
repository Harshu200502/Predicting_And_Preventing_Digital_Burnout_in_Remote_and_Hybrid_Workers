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
# Enable CORS for all routes and origins
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

# Initialize database
init_db()

# DEMO USER DATABASE (Session-Based Authentication & RBAC)
# For demo portability, we use an in-memory dictionary.
users = {
    "admin": {"password": "password123", "name": "System Designer"},
    "harsh": {"password": "harsh", "name": "Harsh"}
}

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

@app.route('/api/signup', methods=['POST'])
def signup():
    """
    User Registration Endpoint
    """
    data = request.json
    username = data.get('username')
    password = data.get('password')
    name = data.get('name', username)

    if not username or not password:
        return jsonify({"error": "Identity credentials required."}), 400
    
    if username in users:
        return jsonify({"error": "Primary Key Collision: User already exists."}), 400
    
    users[username] = {"password": password, "name": name}
    return jsonify({"message": "Account Provisioned Successfully", "user": {"username": username, "name": name}}), 201

@app.route('/api/login', methods=['POST'])
def login():
    """
    User Authentication Endpoint (Session Start)
    """
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Credentials missing."}), 400
    
    user = users.get(username)
    if user and user['password'] == password:
        return jsonify({
            "message": "Access Granted",
            "user": {"username": username, "name": user['name']}
        }), 200
    
    return jsonify({"error": "Access Denied: Invalid Credentials"}), 401

def calculate_temporal_risk(schedule, base_risk):
    # (Existing logic remains exactly same)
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
            
        hourly_risk = min(100, round(base_risk * multiplier, 1))
        trend.append({"time": time_str, "risk": hourly_risk})
    return trend

@app.route('/api/analyze', methods=['POST'])
def analyze():
    # (Existing logic remains exactly same)
    try:
        data = request.json
        if not data: return jsonify({"error": "No data received"}), 400
        schedule = data.get('schedule', [])
        
        try:
            raw_hours = float(data.get('workload', 8))
            raw_support = float(data.get('social_support', 50))
            raw_wlb = float(data.get('wlb', 50))
        except: return jsonify({"error": "Invalid numerical data"}), 400

        risk_score = 0.0
        if raw_hours < 7 and raw_support > 75 and raw_wlb > 75:
            risk_score = 14.5
        elif raw_hours > 12:
            risk_score = min(98.0, 85.0 + (raw_hours - 12) * 2)
        else:
            if model:
                norm_workload = (np.clip(raw_hours * 5.0, 30.0, 59.0) - 30.0) / (59.0 - 30.0)
                norm_support = raw_support / 100.0
                norm_wlb = raw_wlb / 100.0
                input_arr = np.array([[norm_workload, 1.0 - norm_support, 1.0 - norm_wlb]], dtype=float)
                risk_score = round(model.predict_proba(input_arr)[0][1] * 100, 2)
            else: risk_score = 50.0

        risk_level = "High" if risk_score > 75 else "Moderate" if risk_score > 40 else "Low"
        trend_data = calculate_temporal_risk(schedule, risk_score)
        
        features_dict = {'workload': raw_hours, 'social_support': raw_support, 'wlb': raw_wlb}
        modified_schedule, intervention_reason = analyze_schedule(schedule, features_dict)
        
        save_analysis(raw_hours, raw_support, raw_wlb, risk_score, risk_level)
            
        return jsonify({
            "original": schedule, "modified": modified_schedule,
            "burnout_risk": {
                "score": risk_score, "level": risk_level, "reason": intervention_reason,
                "trend": trend_data, "features": features_dict
            },
            "optimization_triggered": (risk_level in ["Moderate", "High"])
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/history', methods=['GET'])
def history():
    try: return jsonify(get_history(7)), 200
    except Exception as e: return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)

