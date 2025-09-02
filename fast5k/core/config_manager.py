#!/usr/bin/env python3
"""
Configuration Manager for Fast5K Taiwan Runner Registration
Manages user configurations in SQLite database
"""

import sqlite3
import json
from typing import Dict, List, Optional
from dataclasses import asdict
from pathlib import Path

from fast5k.config import RegistrationConfig


class ConfigManager:
    """Manages user configurations in SQLite database"""
    
    def __init__(self, db_path: str = "storage/configs/user_configs.db"):
        self.db_path = db_path
        self._ensure_db_dir()
        self._init_database()
    
    def _ensure_db_dir(self):
        """Ensure database directory exists"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    def _init_database(self):
        """Initialize SQLite database for user configurations"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # User configurations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_configs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    config_data TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
    
    def save_config(self, name: str, config: RegistrationConfig) -> bool:
        """Save user configuration"""
        try:
            config_json = json.dumps(asdict(config), ensure_ascii=False, indent=2)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO user_configs (name, config_data, updated_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                """, (name, config_json))
                conn.commit()
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def load_config(self, name: str) -> Optional[RegistrationConfig]:
        """Load user configuration"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT config_data FROM user_configs WHERE name = ?", (name,))
                row = cursor.fetchone()
                
                if row:
                    config_data = json.loads(row[0])
                    return RegistrationConfig(**config_data)
            return None
        except Exception as e:
            print(f"Error loading config: {e}")
            return None
    
    def list_configs(self) -> List[str]:
        """List all configuration names"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM user_configs ORDER BY updated_at DESC")
                return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error listing configs: {e}")
            return []
    
    def delete_config(self, name: str) -> bool:
        """Delete user configuration"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM user_configs WHERE name = ?", (name,))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error deleting config: {e}")
            return False
