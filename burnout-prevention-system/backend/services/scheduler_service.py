import re
from datetime import datetime, timedelta
try:
    from db import get_recent_risk_levels
except ImportError:
    # Fallback for when running directly or in different context
    def get_recent_risk_levels(count): return []

# Intervention Library Categories
INTERVENTION_LIBRARY = {
    'physical': ['5-min Desk Stretch', 'Eye Rest / 20-20-20 Rule'],
    'social': ['Drop a thank-you message to a peer', 'Quick 5-min coffee sync'],
    'recovery': ['Set a hard-stop boundary for 6 PM', '10-min Power Nap/Rest', '🧘 Breathing Exercises'],
    'escalated': ['🛑 RECOMMENDED: Personal Day / Half-Day Off']
}

def analyze_schedule(schedule_data, features):
    """
    Scans a schedule for gaps and injects context-aware interventions.
    Returns (modified_schedule, reason)
    """
    if not schedule_data:
        return [], "No schedule provided"

    # Determine primary risk driver and intervention category
    workload = features.get('workload', 0.5)
    social_support = features.get('social_support', 0.5)
    wlb = features.get('wlb', 0.5)

    # 1. Check for Trend Escalation (3 consecutive Moderate/High)
    recent_risks = get_recent_risk_levels(3)
    is_trend_critical = len(recent_risks) >= 3 and all(r in ['Moderate', 'High'] for r in recent_risks)

    if is_trend_critical:
        category = 'escalated'
        reason = "CRITICAL: Moderate/High risk sustained for 3 sessions. Escalating to recovery leave suggestion."
    elif workload > 0.7:
        category = 'physical'
        reason = "Selected due to high workload intensity (>70%)"
    elif social_support < 0.4:
        category = 'social'
        reason = "Selected due to low social support baseline (<40%)"
    else:
        category = 'recovery'
        reason = "Default recovery protocol to maintain WLB energy"

    interventions = INTERVENTION_LIBRARY[category]
    
    # Sort schedule by start time
    sorted_schedule = sorted(schedule_data, key=lambda x: x['start'])
    
    modified_schedule = []
    
    for i in range(len(sorted_schedule)):
        current_event = sorted_schedule[i]
        modified_schedule.append(current_event)
        
        if i < len(sorted_schedule) - 1:
            next_event = sorted_schedule[i+1]
            
            # Parse times
            current_end = datetime.strptime(current_event['end'], "%H:%M")
            next_start = datetime.strptime(next_event['start'], "%H:%M")
            
            gap = next_start - current_end
            
            # If gap is 15 minutes or more, inject intervention
            if gap >= timedelta(minutes=15):
                # Put a 10-minute intervention in the middle of the gap
                duration = 10
                exercise_start = current_end + (gap - timedelta(minutes=duration)) / 2
                exercise_end = exercise_start + timedelta(minutes=duration)
                
                selected_task = interventions[0] if len(interventions) == 1 else interventions[i % len(interventions)]
                
                modified_schedule.append({
                    'title': f"{selected_task} (AI Suggestion)",
                    'start': exercise_start.strftime("%H:%M"),
                    'end': exercise_end.strftime("%H:%M"),
                    'type': 'prevention'
                })
                
    return modified_schedule, reason
