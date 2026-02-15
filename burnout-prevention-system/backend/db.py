import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'burnout.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            workload REAL,
            social_support REAL,
            wlb REAL,
            risk_score REAL,
            risk_level TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_analysis(workload, social_support, wlb, risk_score, risk_level):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO analysis_history (workload, social_support, wlb, risk_score, risk_level)
        VALUES (?, ?, ?, ?, ?)
    ''', (workload, social_support, wlb, risk_score, risk_level))
    conn.commit()
    conn.close()

def get_history(days=7):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    # Fetch records from the last N days
    cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute('''
        SELECT timestamp, risk_score, risk_level 
        FROM analysis_history 
        WHERE timestamp >= ?
        ORDER BY timestamp ASC
    ''', (cutoff_date,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_recent_risk_levels(count=3):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT risk_level 
        FROM analysis_history 
        ORDER BY timestamp DESC 
        LIMIT ?
    ''', (count,))
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]
