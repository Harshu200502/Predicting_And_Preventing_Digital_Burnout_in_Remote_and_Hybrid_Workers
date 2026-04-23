import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_refined_heuristics():
    print("--- Testing Refined Heuristics (Protocol 13.1) ---")
    
    test_cases = [
        {
            "name": "Poor Sleep Penalty: 40 hours, Poor Sleep, WLB Average, Secure MH",
            "payload": {"hours_worked": 40, "sleep_quality": "Poor", "wlb_rating": 2, "mh_resources": "Yes"},
            "expected_score": 5.5 # Base 4.0 + Poor Sleep 2.0 - Secure MH 0.5 = 5.5
        },
        {
            "name": "Healthy: 35 hours, Good Sleep, WLB Average, Secure MH",
            "payload": {"hours_worked": 35, "sleep_quality": "Good", "wlb_rating": 2, "mh_resources": "Yes"},
            "expected_score": 2.3 # Base 2.75 ~ 2.8 - Secure MH 0.5 = 2.3
        },
        {
            "name": "Danger Modifiers: 56 hours, Poor Sleep, WLB Average, Insecure MH",
            "payload": {"hours_worked": 56, "sleep_quality": "Poor", "wlb_rating": 2, "mh_resources": "No"},
            "expected_score": 10.0 # Base 7.1 + Poor Sleep 2.0 + Insecure MH 1.0 = 10.1 -> Max 10.0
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
            
            if abs(score - case['expected_score']) < 0.2:
                print("SUCCESS: Score aligns with expectation")
            else:
                print(f"FAILURE: Expected ~{case['expected_score']}, got {score}")
        except Exception as e:
            print(f"ERROR: {e}")

if __name__ == "__main__":
    test_refined_heuristics()
