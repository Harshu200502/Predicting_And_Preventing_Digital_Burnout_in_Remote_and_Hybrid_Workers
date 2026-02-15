import pandas as pd
from sklearn.preprocessing import MinMaxScaler
import joblib
import re
import os

print("--- 🚀 Normalization Script: Version 2.0 (Stable) ---")

# 1. Detect Files
survey_csv = 'mental_health_workplace_survey.csv'
custom_xlsx = 'Work Arrangement and Employee Experience Survey.xlsx'

if not os.path.exists(survey_csv) or not os.path.exists(custom_xlsx):
    print("❌ ERROR: Required files missing. Ensure CSV and XLSX are in the same folder.")
    exit()

# 2. Reading Data
print("Reading Data...")
df1_raw = pd.read_csv(survey_csv)
df2_raw = pd.read_excel(custom_xlsx)

# --- LOGIC: Feature Mapping ---
print("Mapping features and cleaning data...")

# Dataset 1
df1 = df1_raw[['Age', 'WorkHoursPerWeek', 'StressLevel', 'SleepHours', 'BurnoutRisk']].copy()
df1.columns = ['age', 'work_hours', 'stress', 'sleep', 'burnout_risk']

# Dataset 2 Cleaning
def clean_numeric(val):
    """Force value to be a number, stripping any text or dates."""
    if isinstance(val, (int, float)):
        return float(val)
    # If it's a date or string, extract only the first number found
    nums = re.findall(r'\d+', str(val))
    return float(nums[0]) if nums else 0.0

h_col = 'On average, how many hours do you work per week?'
b_col = 'What is your current level of burnout?'
a_col = 'What is your age?'

# Map text burnout to 0-1 scale
b_map = {'Low': 0.2, 'Moderate': 0.5, 'High': 0.8, 'Extremely High': 1.0}
burnout_values = df2_raw[b_col].map(b_map).fillna(0.5)

df2 = pd.DataFrame({
    'age': df2_raw[a_col].apply(clean_numeric),
    'work_hours': df2_raw[h_col].apply(clean_numeric),
    'stress': burnout_values,
    'sleep': 7.0, # Average placeholder
    'burnout_risk': (burnout_values > 0.6).astype(int)
})

# --- LOGIC: The "Magic Fix" ---
# Force everything to numeric just in case Excel snuck a date in
combined = pd.concat([df1, df2], ignore_index=True)
cols = ['age', 'work_hours', 'stress', 'sleep']

for col in cols:
    # This turns any remaining dates/errors into NaN, then fills them with the average
    combined[col] = pd.to_numeric(combined[col], errors='coerce')
    combined[col] = combined[col].fillna(combined[col].mean())

# --- LOGIC: Normalizing ---
print("Normalizing (Scaling to 0-1)...")
scaler = MinMaxScaler()
combined[cols] = scaler.fit_transform(combined[cols])

# 5. Saving
joblib.dump(scaler, 'scaler.pkl')
combined.to_csv('processed_training_data.csv', index=False)

print("\n--- ✅ SUCCESS! ---")
print(f"Total Rows: {len(combined)}")
print("Files Created: 'processed_training_data.csv' and 'scaler.pkl'")