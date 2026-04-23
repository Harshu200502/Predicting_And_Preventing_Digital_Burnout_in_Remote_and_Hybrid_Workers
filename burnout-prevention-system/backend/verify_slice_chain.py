import requests

BASE_URL = "http://127.0.0.1:5000"

def test_slice_and_chain():
    print("=" * 60)
    print("SLICE-AND-CHAIN VERIFICATION (Protocol 13.3)")
    print("=" * 60)

    # --- TEST 1: 3-hour block -> Work(90) + Break(15) + Work(90) ---
    print("\n--- TEST 1: 3-hour block (180 min) ---")
    payload = {
        "user_id": "test", "optimize": True,
        "schedule": [
            {"id": "t1", "start": "09:00", "end": "12:00", "type": 0, "title": "Deep Work"}
        ]
    }
    r = requests.post(f"{BASE_URL}/api/predict", json=payload).json()
    opt = r['optimized_routine']
    print("Result:")
    for t in opt:
        print(f"  {t['start']} -> {t['end']} | {t['title']} (type={t['type']}, injected={t.get('is_injected', False)})")
    
    assert len(opt) == 3, f"Expected 3 items, got {len(opt)}"
    assert opt[0]['start'] == '09:00' and opt[0]['end'] == '10:30' and opt[0]['type'] == 0
    assert opt[1]['start'] == '10:30' and opt[1]['end'] == '10:45' and opt[1]['type'] == 1
    assert opt[2]['start'] == '10:45' and opt[2]['end'] == '12:15' and opt[2]['type'] == 0
    print("  PASS: 180min -> Work(90) + Break(15) + Work(90)")

    # --- TEST 2: 2-hour block -> Work(90) + Break(15) + Work(30) ---
    print("\n--- TEST 2: 2-hour block (120 min) ---")
    payload['schedule'] = [
        {"id": "t2", "start": "09:00", "end": "11:00", "type": 0, "title": "Coding"}
    ]
    r = requests.post(f"{BASE_URL}/api/predict", json=payload).json()
    opt = r['optimized_routine']
    print("Result:")
    for t in opt:
        print(f"  {t['start']} -> {t['end']} | {t['title']} (type={t['type']})")
    
    assert len(opt) == 3, f"Expected 3 items, got {len(opt)}"
    assert opt[0]['end'] == '10:30' and opt[1]['end'] == '10:45' and opt[2]['end'] == '11:15'
    print("  PASS: 120min -> Work(90) + Break(15) + Work(30)")

    # --- TEST 3: No double breaks ---
    print("\n--- TEST 3: Work + Break + Work (no double breaks) ---")
    payload['schedule'] = [
        {"id": "t3", "start": "09:00", "end": "11:30", "type": 0, "title": "Work A"},
        {"id": "t4", "start": "11:30", "end": "11:45", "type": 1, "title": "Coffee"},
        {"id": "t5", "start": "11:45", "end": "14:00", "type": 0, "title": "Work B"}
    ]
    r = requests.post(f"{BASE_URL}/api/predict", json=payload).json()
    opt = r['optimized_routine']
    print("Result:")
    for t in opt:
        print(f"  {t['start']} -> {t['end']} | {t['title']} (type={t['type']}, injected={t.get('is_injected', False)})")
    
    # Check no consecutive breaks
    for i in range(len(opt) - 1):
        assert not (opt[i]['type'] == 1 and opt[i+1]['type'] == 1), \
            f"DOUBLE BREAK at index {i} and {i+1}!"
    print("  PASS: No double breaks detected")

    # --- TEST 4: Short block (60 min) -> No slicing ---
    print("\n--- TEST 4: Short block (60 min) ---")
    payload['schedule'] = [
        {"id": "t6", "start": "09:00", "end": "10:00", "type": 0, "title": "Standup"}
    ]
    r = requests.post(f"{BASE_URL}/api/predict", json=payload).json()
    opt = r['optimized_routine']
    print("Result:")
    for t in opt:
        print(f"  {t['start']} -> {t['end']} | {t['title']} (type={t['type']})")
    
    assert len(opt) == 1, f"Expected 1 item, got {len(opt)}"
    assert opt[0]['start'] == '09:00' and opt[0]['end'] == '10:00'
    print("  PASS: 60min block passed through unchanged")

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED")
    print("=" * 60)

if __name__ == "__main__":
    test_slice_and_chain()
