import os
import sqlite3
from datetime import datetime, timedelta

# PROTOCOL 10.0 - SYSTEM RECOVERY & UI FLOURISH
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), 'burnout.db'))

def init_db():
    print(f"[RECOVERY] Re-initializing Database at: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Total Reset: Purge existing schema
    cursor.execute('DROP TABLE IF EXISTS analysis_history')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            user_id TEXT,
            hours_worked REAL,
            category_code INTEGER, -- 0 for Work, 1 for Break
            start_time TEXT,
            end_time TEXT,
            mh_resources INTEGER,   -- 1: Yes, 0: No
            wlb_rating INTEGER,     -- 0-3
            isolation_rating INTEGER, -- 0-3
            sleep_quality INTEGER,   -- 0-2 (Poor-Good)
            risk_score REAL,
            risk_level TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_analysis(user_id, hours, category_code, start_time, end_time, mh, wlb, isolation, sleep, risk_score, risk_level):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO analysis_history (
            user_id, hours_worked, category_code, start_time, end_time,
            mh_resources, wlb_rating, isolation_rating, sleep_quality, 
            risk_score, risk_level
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, hours, category_code, start_time, end_time, mh, wlb, isolation, sleep, risk_score, risk_level))
    conn.commit()
    conn.close()

def get_history(user_id, days=7):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute('''
        SELECT timestamp, risk_score, risk_level, category_code, start_time, end_time
        FROM analysis_history 
        WHERE user_id = ? AND timestamp >= ?
        ORDER BY timestamp ASC
    ''', (user_id, cutoff_date))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

if __name__ == "__main__":
    init_db()
