import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import json

DB_NAME = "radiology.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    
    # Patients table
    c.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Studies/Analysis Results table
    c.execute('''
        CREATE TABLE IF NOT EXISTS studies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            study_date DATE,
            nodules_detected BOOLEAN,
            tumor_size_pixels INTEGER,
            malignancy_probability REAL,
            classification TEXT,
            confidence REAL,
            growth_percentage REAL,
            report_path TEXT,
            image_path TEXT,
            gradcam_path TEXT,
            FOREIGN KEY (patient_id) REFERENCES patients (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_or_create_patient(name: str, age: int):
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute('SELECT id FROM patients WHERE name = ?', (name,))
    patient = c.fetchone()
    
    if patient:
        patient_id = patient['id']
    else:
        c.execute('INSERT INTO patients (name, age) VALUES (?, ?)', (name, age))
        patient_id = c.lastrowid
        conn.commit()
    
    conn.close()
    return patient_id

def save_analysis_result(patient_id: int, result: Dict):
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute('''
        INSERT INTO studies (
            patient_id, study_date, nodules_detected, tumor_size_pixels,
            malignancy_probability, classification, confidence, growth_percentage,
            image_path, gradcam_path
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        patient_id,
        datetime.now().date(),
        result.get('nodules_detected', False),
        result.get('tumor_size', 0),
        result.get('malignancy_prob', 0.0),
        result.get('classification', 'Unknown'),
        result.get('confidence', 0.0),
        result.get('growth_percentage', 0.0),
        result.get('image_path', ''),
        result.get('gradcam_path', '')
    ))
    
    study_id = c.lastrowid
    conn.commit()
    conn.close()
    return study_id

def get_patient_history(name: str) -> List[Dict]:
    conn = get_db_connection()
    c = conn.cursor()
    
    # Get patient ID
    c.execute('SELECT id FROM patients WHERE name = ?', (name,))
    patient = c.fetchone()
    
    if not patient:
        conn.close()
        return []
    
    # Get studies
    c.execute('''
        SELECT * FROM studies 
        WHERE patient_id = ? 
        ORDER BY study_date DESC
    ''', (patient['id'],))
    
    rows = c.fetchall()
    history = [dict(row) for row in rows]
    
    conn.close()
    return history

def get_last_study(patient_id: int) -> Optional[Dict]:
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute('''
        SELECT * FROM studies 
        WHERE patient_id = ? 
        ORDER BY study_date DESC 
        LIMIT 1
    ''', (patient_id,))
    
    row = c.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None

def get_study_by_id(study_id: int) -> Optional[Dict]:
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM studies WHERE id = ?', (study_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def get_patient(patient_id: int) -> Optional[Dict]:
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM patients WHERE id = ?', (patient_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

if __name__ == "__main__":
    init_db()
    print("Database initialized.")
