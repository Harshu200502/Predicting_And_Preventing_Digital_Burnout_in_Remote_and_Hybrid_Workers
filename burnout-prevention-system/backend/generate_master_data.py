import pandas as pd
import numpy as np
import os

def generate_data(num_rows=15000):
    np.random.seed(42)
    
    # 5 Specified Features
    hours = np.random.randint(20, 71, size=num_rows)  # 20 to 70 hours
    mental_health = np.random.randint(0, 2, size=num_rows)  # 0: No, 1: Yes
    balance = np.random.randint(0, 4, size=num_rows)  # 0: Poor, 1: Fair, 2: Good, 3: Excellent
    isolation = np.random.randint(0, 4, size=num_rows)  # 0: Low, 1: Moderate, 2: High, 3: Very High
    sleep = np.random.randint(0, 3, size=num_rows)  # 0: Poor, 1: Fair, 2: Good
    
    data = pd.DataFrame({
        'Hours_Worked_Per_Week': hours,
        'Access_to_Mental_Health_Resources': mental_health,
        'Work_Life_Balance_Rating': balance,
        'Social_Isolation_Rating': isolation,
        'Sleep_Quality': sleep
    })
    
    # CORRECTED RISK LOGIC (v10.0)
    # Higher hours = higher risk
    # No resources (0) = higher risk
    # Lower sleep (0) = higher risk
    # Lower balance (0) = higher risk
    # Higher isolation (3) = higher risk
    
    n_hours = (hours - 20) / 50
    n_resources = 1 - mental_health # 1 if No, 0 if Yes
    n_balance = (3 - balance) / 3
    n_isolation = isolation / 3
    n_sleep = (2 - sleep) / 2
    
    # Weighted Probability
    prob = (0.35 * n_hours) + (0.15 * n_resources) + (0.15 * n_balance) + (0.2 * n_isolation) + (0.15 * n_sleep)
    
    # Target: 1 if prob > 0.5 (with noise)
    noise = np.random.normal(0, 0.05, num_rows)
    data['Burnout_Risk'] = ((prob + noise) > 0.5).astype(int)
    
    # Force Burnout Floor: 50+ hours + Poor sleep (0) = High Risk (1)
    floor_mask = (hours >= 50) & (sleep == 0)
    data.loc[floor_mask, 'Burnout_Risk'] = 1
    
    # Path
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    FILE_PATH = os.path.join(DATA_DIR, 'Master_Training_Data.csv')
    data.to_csv(FILE_PATH, index=False)
    print(f"Generated 15,000 rows with PROTOCOL 10.0 logic in {FILE_PATH}")

if __name__ == "__main__":
    generate_data()
