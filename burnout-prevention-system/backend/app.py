from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
from db import init_db, save_analysis, get_history

app = Flask(__name__)
# SMART RECOVERY ENGINE
CORS(app, resources={r"/api/*": {"origins": ["http://127.0.0.1:5173", "http://localhost:5173"]}}, supports_credentials=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.normpath(os.path.join(BASE_DIR, 'models', 'burnout_model.pkl'))

init_db()

def load_model():
    if os.path.exists(MODEL_PATH):
        try:
            return joblib.load(MODEL_PATH)
        except Exception as e:
            print(f"[ERROR] Model load failure: {e}")
            return None
    return None

model = load_model()
print("DEBUG: Loading model from", MODEL_PATH)
if model:
    print("DEBUG: Model features are", getattr(model, 'feature_names_in_', 'Unknown'))

RES_MAP = {"Yes": 1, "No": 0}
SLEEP_MAP = {"Poor": 0, "Average": 1, "Good": 2}

def time_to_mins(time_str):
    try:
        h, m = map(int, time_str.split(':'))
        return h * 60 + m
    except:
        return 0

def mins_to_time(mins):
    mins = int(mins) % (24 * 60) # Wrap around midnight
    h = mins // 60
    m = mins % 60
    return f"{h:02d}:{m:02d}"

def optimize_schedule(schedule):
    """
    Deterministic Temporal Ripple Engine:
    Finds work > 90 mins, injects 15 min break, and ripples the times forward.
    Absolute Determinism using integer-based time shift arithmetic.
    """
    optimized = []
    if not schedule:
        return [], False

    buffer_added = False
    
    # Track ripple effect time shifts
    time_shift = 0
    
    for i, task in enumerate(schedule):
        orig_id = task.get('id', f'task_{i}')
        orig_start = time_to_mins(task.get('start', '00:00'))
        orig_end = time_to_mins(task.get('end', '00:00'))
        duration = orig_end - orig_start
        if duration <= 0: duration += 24 * 60 # Handle overnight
        
        # Calculate actual start and end adding the accumulated ripple shift
        actual_start_mins = orig_start + time_shift
        actual_end_mins = actual_start_mins + duration
        
        if task.get('type') == 0 and duration > 90:
            # First 90 mins of work
            split_end_mins = actual_start_mins + 90
            optimized.append({
                'id': orig_id,
                'type': 0,
                'start': mins_to_time(actual_start_mins),
                'end': mins_to_time(split_end_mins),
                'title': task.get('title', 'Work')
            })
            
            # Inject 15 min Break
            break_end_mins = split_end_mins + 15
            optimized.append({
                'id': f"{orig_id}_break",
                'type': 1,
                'start': mins_to_time(split_end_mins),
                'end': mins_to_time(break_end_mins),
                'title': 'AI Recovery Break',
                'is_injected': True
            })
            
            # Remainder of the work
            rem_duration = duration - 90
            final_end_mins = break_end_mins + rem_duration
            optimized.append({
                'id': f"{orig_id}_rem",
                'type': 0,
                'start': mins_to_time(break_end_mins),
                'end': mins_to_time(final_end_mins),
                'title': f"{task.get('title', 'Work')} (Cont.)"
            })
            
            # Add 15 minutes to every task that follows
            time_shift += 15
            buffer_added = True
        else:
            # Shift normally
            optimized.append({
                'id': orig_id,
                'type': task.get('type', 0),
                'start': mins_to_time(actual_start_mins),
                'end': mins_to_time(actual_end_mins),
                'title': task.get('title', '')
            })

    return optimized, buffer_added

def calculate_category_trend(schedule, base_risk):
    """
    Trend Graph Mapping: Generates hourly trend based directly on category_code.
    Work (0) increases risk slightly, Break (1) decreases it slightly.
    """
    trend = []
    # Create a quick dict mapping hour to the predominant category in that hour
    hourly_categories = {}
    for task in schedule:
        try:
            start_h = int(task['start'].split(':')[0])
            end_h = int(task['end'].split(':')[0])
            cat = task.get('type', 0)
            for h in range(start_h, end_h + 1): # Simplified assumption
                hourly_categories[h] = cat
        except: continue
        
    current_risk = base_risk
    for hour in range(8, 20):
        time_str = f"{hour:02d}:00"
        
        # Adjust based on category
        cat = hourly_categories.get(hour, 0) # Default to Work behavior
        if cat == 0: 
            current_risk = min(10.0, current_risk + 0.3) # Risk Spike
        else:
            current_risk = max(0.0, current_risk - 0.8)  # Recovery Dip
            
        trend.append({"time": time_str, "risk": round(current_risk, 1)})
        
    return trend

@app.route('/api/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        if not data: return jsonify({"error": "No data received"}), 400
        
        user_id = data.get('user_id', 'Guest_User')
        schedule = data.get('schedule', [])
        optimize_flag = data.get('optimize', False)

        raw_hours = float(data.get('hours_worked', 40))
        raw_mh = data.get('mh_resources', 'No')
        raw_wlb = int(data.get('wlb_rating', 2))
        raw_isolation = int(data.get('isolation', 1))
        raw_sleep = data.get('sleep_quality', 'Average')
        
        mh_val = RES_MAP.get(raw_mh, 0)
        sleep_val = SLEEP_MAP.get(raw_sleep, 1)

        # PROTOCOL 10.0 FALLBACK GUARD
        is_critical = (raw_hours >= 50) and (sleep_val == 0)
        
        risk_score = 0
        risk_level = "Healthy"

        if is_critical:
            risk_score = 9.5
            risk_level = "High"
        elif model:
            features = {
                'Hours_Worked_Per_Week': raw_hours,
                'Access_to_Mental_Health_Resources': mh_val,
                'Work_Life_Balance_Rating': raw_wlb,
                'Social_Isolation_Rating': raw_isolation,
                'Sleep_Quality': sleep_val
            }
            input_df = pd.DataFrame([features])
            risk_prob = model.predict_proba(input_df)[0][1]
            risk_score = round(risk_prob * 10, 1)
            
            if risk_score >= 6.5: risk_level = "High"
            elif risk_score >= 4.5: risk_level = "Moderate"
            else: risk_level = "Healthy"
        else:
            score = (raw_hours / 80) * 5 + (2 - sleep_val) * 2 + (3 - raw_wlb) * 1
            risk_score = min(9.9, round(score, 1))
            if risk_score >= 7.0: risk_level = "High"
            elif risk_score >= 4.0: risk_level = "Moderate"
            else: risk_level = "Healthy"

        # **AI Buffer Injection** -> Run if explicitly requested OR Risk is High
        final_schedule = schedule
        optimization_triggered = False
        if optimize_flag or risk_level == "High":
             final_schedule, optimization_triggered = optimize_schedule(schedule)

        # Trend Graph Mapping
        trend_data = calculate_category_trend(final_schedule, risk_score)
        
        # Save History
        for task in final_schedule:
            save_analysis(
                user_id, raw_hours, task.get('type', 0), task.get('start', '08:00'), task.get('end', '09:00'),
                mh_val, raw_wlb, raw_isolation, sleep_val, risk_score, risk_level
            )

        return jsonify({
            "user_id": user_id,
            "burnout_risk": {
                "score": risk_score,
                "level": risk_level,
                "trend": trend_data
            },
            "schedule": final_schedule,
            "optimized_routine": final_schedule,
            "optimization_triggered": optimization_triggered
        }), 200

    except Exception as e:
        print(f"[RECOVERY ERROR] {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/history', methods=['GET'])
def history():
    try:
        user_id = request.args.get('user_id', 'Guest_User')
        data = get_history(user_id)
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
