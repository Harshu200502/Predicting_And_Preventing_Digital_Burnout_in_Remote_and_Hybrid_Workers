import requests

BASE_URL = "http://127.0.0.1:5000"

def test(name, schedule, expected_sequence):
    payload = {"user_id": "test", "optimize": True, "schedule": schedule}
    r = requests.post(f"{BASE_URL}/api/predict", json=payload).json()
    opt = r.get('optimized_routine', [])
    
    print(f"\n--- {name} ---")
    for t in opt:
        dur = _dur(t)
        tag = "BREAK" if t['type'] == 1 else "WORK "
        inj = " [INJECTED]" if t.get('is_injected') else ""
        print(f"  {t['start']} -> {t['end']}  {tag} ({dur}m) | {t['title']}{inj}")
    
    actual = [(t['type'], _dur(t)) for t in opt]
    if actual == expected_sequence:
        print(f"  PASS")
        return True
    else:
        print(f"  FAIL")
        print(f"     Expected: {expected_sequence}")
        print(f"     Got:      {actual}")
        return False

def _dur(t):
    s = t['start'].split(':')
    e = t['end'].split(':')
    return (int(e[0])*60+int(e[1])) - (int(s[0])*60+int(s[1]))

def main():
    print("=" * 60)
    print("TIMELINE RECONSTRUCTOR v14.0 - VERIFICATION")
    print("=" * 60)
    results = []

    # TEST 1: 3h block -> Work(90) + Break(15) + Work(90)
    results.append(test(
        "3h single block (180 min)",
        [{"id": "t1", "start": "09:00", "end": "12:00", "type": 0, "title": "Deep Work"}],
        [(0, 90), (1, 15), (0, 90)]
    ))

    # TEST 2: 2h block -> Work(90) + Break(15) + Work(30)
    results.append(test(
        "2h single block (120 min)",
        [{"id": "t2", "start": "09:00", "end": "11:00", "type": 0, "title": "Coding"}],
        [(0, 90), (1, 15), (0, 30)]
    ))

    # TEST 3: Two consecutive 90-min work blocks
    results.append(test(
        "Two consecutive 90-min work blocks",
        [
            {"id": "t3", "start": "09:00", "end": "10:30", "type": 0, "title": "Session A"},
            {"id": "t4", "start": "10:30", "end": "12:00", "type": 0, "title": "Session B"}
        ],
        [(0, 90), (1, 15), (0, 90)]
    ))

    # TEST 4: Short block (60 min) - no slicing
    results.append(test(
        "Short block (60 min) - no changes",
        [{"id": "t5", "start": "09:00", "end": "10:00", "type": 0, "title": "Standup"}],
        [(0, 60)]
    ))

    # TEST 5: Work + existing Break + Work (break resets counter)
    results.append(test(
        "Work(120) + Break(15) + Work(120)",
        [
            {"id": "t6", "start": "09:00", "end": "11:00", "type": 0, "title": "Morning"},
            {"id": "t7", "start": "11:00", "end": "11:15", "type": 1, "title": "Coffee"},
            {"id": "t8", "start": "11:15", "end": "13:15", "type": 0, "title": "Afternoon"}
        ],
        [(0, 90), (1, 15), (0, 30), (1, 15), (0, 90), (1, 15), (0, 30)]
    ))

    # TEST 6: Three consecutive 60-min blocks (cumulative tracking)
    # T1(60): cum=60, no break, peek: next is work but cum<90
    # T2(60): chunk=30(fills to 90), boundary break injected, chunk=30, cum=30
    # T3(60): chunk=60(fills to 90), no next task so no boundary break
    # Expected: W(60) + W(30) + Brk(15) + W(30) + W(60)
    results.append(test(
        "Three consecutive 60-min work blocks",
        [
            {"id": "t9", "start": "09:00", "end": "10:00", "type": 0, "title": "Block A"},
            {"id": "t10", "start": "10:00", "end": "11:00", "type": 0, "title": "Block B"},
            {"id": "t11", "start": "11:00", "end": "12:00", "type": 0, "title": "Block C"}
        ],
        [(0, 60), (0, 30), (1, 15), (0, 30), (0, 60)]
    ))

    passed = sum(1 for r in results if r)
    print(f"\n{'='*60}")
    print(f"RESULTS: {passed}/{len(results)} tests passed")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
