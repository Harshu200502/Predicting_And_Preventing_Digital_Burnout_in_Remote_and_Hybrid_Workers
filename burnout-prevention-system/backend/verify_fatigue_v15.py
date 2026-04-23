import requests

BASE_URL = "http://127.0.0.1:5000"

def test(name, schedule, expected):
    payload = {"user_id": "test", "optimize": True, "schedule": schedule}
    r = requests.post(f"{BASE_URL}/api/predict", json=payload).json()
    opt = r.get('optimized_routine', [])
    
    print(f"\n--- {name} ---")
    for t in opt:
        dur = _dur(t)
        tag = "BREAK" if t['type'] == 1 else "WORK "
        inj = " [INJ]" if t.get('is_injected') else ""
        print(f"  {t['start']} -> {t['end']}  {tag} ({dur}m) | {t['title']}{inj}")
    
    actual_simple = [(t['type'], _dur(t)) for t in opt]
    if actual_simple == expected:
        print(f"  PASS")
        return True
    else:
        print(f"  FAIL")
        print(f"     Expected: {expected}")
        print(f"     Got:      {actual_simple}")
        return False

def _dur(t):
    s = t['start'].split(':')
    e = t['end'].split(':')
    return (int(e[0])*60+int(e[1])) - (int(s[0])*60+int(s[1]))

def main():
    print("=" * 65)
    print("DYNAMIC FATIGUE ALIGNMENT v15.0 - FINAL VERIFICATION")
    print("=" * 65)
    results = []

    # T1: 3h block -> W(90) + Recovery(15) + W(90)
    results.append(test(
        "TIER 2: 3h block -> Recovery at 90min",
        [{"id": "t1", "start": "09:00", "end": "12:00", "type": 0, "title": "Deep Work"}],
        [(0, 90), (1, 15), (0, 90)]
    ))

    # T2: Two consecutive 60-min work blocks
    # W(60) cum=60, Micro(5) cum=60, W(30) cum=90, Recovery(15), W(30)
    results.append(test(
        "TIER 1+2: Micro-Break + Recovery",
        [
            {"id": "t2", "start": "09:00", "end": "10:00", "type": 0, "title": "Task A"},
            {"id": "t3", "start": "10:00", "end": "11:00", "type": 0, "title": "Task B"}
        ],
        [(0, 60), (1, 5), (0, 30), (1, 15), (0, 30)]
    ))

    # T3: Short block -> no changes
    results.append(test(
        "NO-OP: 60-min block",
        [{"id": "t4", "start": "09:00", "end": "10:00", "type": 0, "title": "Standup"}],
        [(0, 60)]
    ))

    # T4: Work + Break + Work -> break resets, no micro-break
    results.append(test(
        "RESET: Break resets counter, no micro-break",
        [
            {"id": "t5", "start": "09:00", "end": "10:00", "type": 0, "title": "Morning"},
            {"id": "t6", "start": "10:00", "end": "10:15", "type": 1, "title": "Coffee"},
            {"id": "t7", "start": "10:15", "end": "11:15", "type": 0, "title": "Afternoon"}
        ],
        [(0, 60), (1, 15), (0, 60)]
    ))

    # T5: Deep Focus Window test
    # W(90) -> Recovery(15) [deep_focus=True, threshold=120]
    # -> W(120) -> Mental Reset(10) [deep_focus=False, threshold=90]
    # Total input: 4h15m block
    results.append(test(
        "TIER 3: Deep Focus -> Mental Reset at 120min",
        [{"id": "t8", "start": "09:00", "end": "13:15", "type": 0, "title": "Marathon"}],
        [(0, 90), (1, 15), (0, 120), (1, 10), (0, 45)]
    ))

    # T6: Verify integer math (no 10:60 errors)
    results.append(test(
        "INT-MATH: No 10:60 errors",
        [{"id": "t9", "start": "09:45", "end": "11:45", "type": 0, "title": "Edge Case"}],
        [(0, 90), (1, 15), (0, 30)]
    ))

    passed = sum(1 for r in results if r)
    print(f"\n{'='*65}")
    print(f"RESULTS: {passed}/{len(results)} tests passed")
    print(f"{'='*65}")

if __name__ == "__main__":
    main()
