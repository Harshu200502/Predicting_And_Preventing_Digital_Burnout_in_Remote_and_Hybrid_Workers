import requests
import json

BASE_URL = "http://127.0.0.1:5000/api"

def test_risk_floor():
    print("--- Testing Burnout Risk Floor (50+ hrs, Poor sleep) ---")
    payload = {
        "user_id": "Logic_Tester",
        "category_code": 0,
        "hours_worked": 55,
        "mh_resources": "No",
        "wlb_rating": 2,
        "isolation": 1,
        "sleep_quality": "Poor",
        "schedule": [
            {"start": "09:00", "end": "17:00", "title": "Heavy Work", "type": 0}
        ]
    }
    try:
        response = requests.post(f"{BASE_URL}/predict", json=payload)
        data = response.json()
        score = data['burnout_risk']['score']
        level = data['burnout_risk']['level']
        print(f"Result: Score={score}, Level={level}")
        if score == 9.5 and level == "High":
            print("✅ SUCCESS: Burnout Floor Triggered correctly.")
        else:
            print("❌ FAILURE: Burnout Floor logic mismatch.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_risk_floor()
