import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_heuristics():
    print("--- Testing Deterministic Heuristic Engine (Protocol 13.0) ---")
    
    test_cases = [
        {
            "name": "Healthy: 35 hours, Good Sleep, WLB 3",
            "payload": {"hours_worked": 35, "sleep_quality": "Good", "wlb_rating": 3},
            "expected_level": "Healthy"
        },
        {
            "name": "Moderate: 50 hours, Average Sleep, WLB 2",
            "payload": {"hours_worked": 50, "sleep_quality": "Average", "wlb_rating": 2},
            "expected_level": "Moderate"
        },
        {
            "name": "High: 60 hours, Poor Sleep, WLB 1",
            "payload": {"hours_worked": 60, "sleep_quality": "Poor", "wlb_rating": 1},
            "expected_level": "High"
        }
    ]

    for case in test_cases:
        print(f"\n{case['name']}")
        try:
            response = requests.post(f"{BASE_URL}/api/predict", json={**case['payload'], "user_id": "verify_bot"})
            data = response.json()
            score = data['burnout_risk']['score']
            level = data['burnout_risk']['level']
            print(f"Result -> Score: {score}, Level: {level}")
            
            if level == case['expected_level']:
                print("SUCCESS: Result matches expectation")
            else:
                print(f"FAILURE: Expected {case['expected_level']}, got {level}")
        except Exception as e:
            print(f"ERROR: {e}")

if __name__ == "__main__":
    test_heuristics()
