import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

def train_and_compare():
    # Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    SYNTHETIC_DATA = os.path.join(BASE_DIR, 'models', 'synthetic_burnout_data.csv')
    REAL_DATA = os.path.join(BASE_DIR, 'data', 'cleaned_real_dataset.csv')
    MODEL_PATH = os.path.join(BASE_DIR, 'models', 'burnout_model.pkl')

    results = {}

    # 1. Baseline: Train on Synthetic Data
    if os.path.exists(SYNTHETIC_DATA):
        print(f"--- Phase 1: Training Synthetic Baseline ---")
        df_syn = pd.read_csv(SYNTHETIC_DATA)
        # Note: Synthetic has meeting_density, after_hours_work, digital_support, wlb_efficacy
        X = df_syn.drop('burnout_risk', axis=1)
        y = df_syn['burnout_risk']
        
        # Binary classification for comparison (synthetic had multiple classes, let's treat > 0 as risk)
        y_binary = (y > 0).astype(int)
        
        X_train, X_test, y_train, y_test = train_test_split(X, y_binary, test_size=0.2, random_state=42)
        model_syn = RandomForestClassifier(n_estimators=100, random_state=42)
        model_syn.fit(X_train, y_train)
        y_pred = model_syn.predict(X_test)
        
        results['Synthetic'] = accuracy_score(y_test, y_pred)
        print(f"Synthetic Accuracy: {results['Synthetic']:.4f}")
    else:
        print("Warning: Synthetic data not found for comparison.")

    # 2. Real World: Train on Cleaned Real Dataset
    if os.path.exists(REAL_DATA):
        print(f"\n--- Phase 2: Training Real-World Model ---")
        df_real = pd.read_csv(REAL_DATA)
        # Real has: workload, social_support, wlb, BurnoutRisk
        X = df_real[['workload', 'social_support', 'wlb']]
        y = df_real['BurnoutRisk']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        model_real = RandomForestClassifier(n_estimators=100, random_state=42)
        model_real.fit(X_train, y_train)
        y_pred = model_real.predict(X_test)
        
        results['Real-World'] = accuracy_score(y_test, y_pred)
        print(f"Real-World Accuracy: {results['Real-World']:.4f}")
        print("\nReal-World Classification Report:")
        print(classification_report(y_test, y_pred))

        # Save the real-world model
        print(f"Saving real-world model to {MODEL_PATH}...")
        joblib.dump(model_real, MODEL_PATH)
    else:
        print(f"Error: {REAL_DATA} not found. Run preprocess_real.py first.")

    # 3. Final Comparison Summary
    print("\n--- Final Comparison Summary ---")
    for source, acc in results.items():
        print(f"{source} Model Accuracy: {acc:.4f}")

if __name__ == "__main__":
    train_and_compare()
