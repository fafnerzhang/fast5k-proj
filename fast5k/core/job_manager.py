#!/usr/bin/env python3
"""
Job Manager for Fast5K Taiwan Runner Registration
Manages registration jobs in SQLite database
"""

import sqlite3
from typing import Dict, List, Optional
from pathlib import Path


class JobManager:
    """Manages registration jobs in SQLite database"""
    
    def __init__(self, db_path: str = "storage/logs/registration_jobs.db"):
        self.db_path = db_path
        self._ensure_db_dir()
        self._init_database()
    
    def _ensure_db_dir(self):
        """Ensure database directory exists"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    def _init_database(self):
        """Initialize SQLite database for registration jobs"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Registration jobs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS registration_jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    config_name TEXT NOT NULL,
                    scheduled_time TEXT,
                    status TEXT DEFAULT 'pending',
                    result TEXT,
                    error_message TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    started_at DATETIME,
                    completed_at DATETIME
                )
            """)
            
            conn.commit()
    
    def create_job(self, config_name: str, scheduled_time: Optional[str] = None) -> int:
        """Create a registration job"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO registration_jobs (config_name, scheduled_time)
                    VALUES (?, ?)
                """, (config_name, scheduled_time))
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Error creating job: {e}")
            return -1
    
    def update_job_status(self, job_id: int, status: str, result: str = None, error_message: str = None):
        """Update job status"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                if status == 'running':
                    cursor.execute("""
                        UPDATE registration_jobs 
                        SET status = ?, started_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (status, job_id))
                elif status in ['completed', 'failed']:
                    cursor.execute("""
                        UPDATE registration_jobs 
                        SET status = ?, result = ?, error_message = ?, completed_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (status, result, error_message, job_id))
                else:
                    cursor.execute("""
                        UPDATE registration_jobs 
                        SET status = ?, result = ?, error_message = ?
                        WHERE id = ?
                    """, (status, result, error_message, job_id))
                
                conn.commit()
        except Exception as e:
            print(f"Error updating job status: {e}")
    
    def get_jobs(self, limit: int = 50) -> List[Dict]:
        """Get recent registration jobs"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.row_factory = sqlite3.Row
                cursor.execute("""
                    SELECT * FROM registration_jobs 
                    ORDER BY created_at DESC 
                    LIMIT ?
                """, (limit,))
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error getting jobs: {e}")
            return []
    
    def get_pending_jobs(self) -> List[Dict]:
        """Get all pending jobs"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.row_factory = sqlite3.Row
                cursor.execute("""
                    SELECT * FROM registration_jobs 
                    WHERE status = 'pending'
                    ORDER BY created_at ASC
                """)
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error getting pending jobs: {e}")
            return []
