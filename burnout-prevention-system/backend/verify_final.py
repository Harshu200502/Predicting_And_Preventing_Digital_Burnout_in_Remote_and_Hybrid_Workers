import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_heuristic_guard():
    print("--- Testing Heuristic Guard ---")
    payload = {
        "user_id": "test_user",
        "hours_worked": 55,
        "mh_resources": "No",
        "wlb_rating": 1,
        "isolation": 2,
        "sleep_quality": "Poor",
        "schedule": []
    }
    try:
        response = requests.post(f"{BASE_URL}/api/predict", json=payload)
        data = response.json()
        print(f"Status Code: {response.status_code}")
        print(f"Risk Score: {data['burnout_risk']['score']}")
        print(f"Risk Level: {data['burnout_risk']['level']}")
        print(f"Engine: {data['engine']}")
        
        # Guard should force 9.2 / High
        assert data['burnout_risk']['score'] == 9.2
        assert data['burnout_risk']['level'] == "High"
        assert "Equilibrium Engine v12.0" in data['engine']
        print("SUCCESS: Heuristic Guard Verified")
    except Exception as e:
        print(f"FAILURE: Heuristic Guard Failed: {e}")

def test_formula_logic():
    print("\n--- Testing Formula Logic (Healthy Case) ---")
    # Risk = (Hours * 1.4) + (Isolation * 8) - (WLB * 6) - (Sleep * 12)
    # Low hours, High WLB, High Sleep -> Healthy
    payload = {
        "user_id": "test_user",
        "hours_worked": 30,
        "mh_resources": "Yes",
        "wlb_rating": 3,
        "isolation": 0,
        "sleep_quality": "Good",
        "schedule": []
    }
    try:
        response = requests.post(f"{BASE_URL}/api/predict", json=payload)
        data = response.json()
        print(f"Risk Level: {data['burnout_risk']['level']}")
        assert data['burnout_risk']['level'] == "Healthy"
        print("SUCCESS: Formula Logic Verified")
    except Exception as e:
        print(f"FAILURE: Formula Logic Failed: {e}")

if __name__ == "__main__":
    test_heuristic_guard()
    test_formula_logic()
