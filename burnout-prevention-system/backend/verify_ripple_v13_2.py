import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_ripple_engine():
    print("--- Testing Absolute Temporal Ripple Engine (Protocol 13.2) ---")
    
    # Payload with a >90 min work block followed by another task
    payload = {
        "user_id": "ripple_bot",
        "optimize": True,
        "schedule": [
            {"id": "t1", "start": "09:00", "end": "11:00", "type": 0, "title": "Deep Work"},
            {"id": "t2", "start": "11:00", "end": "12:00", "type": 0, "title": "Meetings"}
        ]
    }

    try:
        response = requests.post(f"{BASE_URL}/api/predict", json=payload)
        data = response.json()
        optimized = data.get('optimized_routine', [])
        
        print("\nOptimized Routine:")
        for t in optimized:
            print(f"- {t['start']} -> {t['end']} | {t['title']} (Injected: {t.get('is_injected', False)})")
        
        # Validation checks
        # t1 should be 09:00 -> 11:00
        # break should be 11:00 -> 11:15
        # t2 should be 11:15 -> 12:15
        
        t1 = optimized[0]
        brk = optimized[1]
        t2 = optimized[2]
        
        if t1['start'] == '09:00' and t1['end'] == '11:00' and \
           brk['is_injected'] and brk['start'] == '11:00' and brk['end'] == '11:15' and \
           t2['start'] == '11:15' and t2['end'] == '12:15':
            print("\nSUCCESS: Ripple Engine physics are absolute and chronologically accurate.")
        else:
            print("\nFAILURE: Ripple physics mismatch.")
            
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_ripple_engine()
