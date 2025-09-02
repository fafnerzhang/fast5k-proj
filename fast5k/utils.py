#!/usr/bin/env python3
"""
Simple SQLite-based HTTP Request Logger
Logs request headers, payload, status code, and response data.
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path


class RequestLogger:
    """Simple SQLite-based logger for HTTP requests and responses"""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the request logger
        
        Args:
            db_path: Path to SQLite database file. If None, uses default path.
        """
        if db_path is None:
            # Create storage/logs directory in the project root
            project_root = Path(__file__).parent.parent
            logs_dir = project_root / "storage" / "logs"
            logs_dir.mkdir(parents=True, exist_ok=True)
            db_path = logs_dir / "requests.db"
        
        self.db_path = str(db_path)
        self._init_database()
    
    def _init_database(self):
        """Initialize the SQLite database and create tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create requests table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    method TEXT NOT NULL,
                    url TEXT NOT NULL,
                    headers TEXT,
                    payload TEXT,
                    status_code INTEGER,
                    response_data TEXT,
                    response_size INTEGER,
                    duration_ms INTEGER,
                    success BOOLEAN,
                    error_message TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create index for common queries
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_timestamp 
                ON requests(timestamp)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_method_url 
                ON requests(method, url)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_status_code 
                ON requests(status_code)
            """)
            
            conn.commit()
    
    def log_request(self, 
                   method: str,
                   url: str,
                   headers: Dict[str, str],
                   payload: Any = None,
                   status_code: Optional[int] = None,
                   response_data: Any = None,
                   duration_ms: Optional[int] = None,
                   success: Optional[bool] = None,
                   error_message: Optional[str] = None) -> int:
        """
        Log a HTTP request/response
        
        Args:
            method: HTTP method (GET, POST, etc.)
            url: Request URL
            headers: Request headers dictionary
            payload: Request payload/data (will be JSON serialized)
            status_code: HTTP status code
            response_data: Response content (will be JSON serialized if dict/list)
            duration_ms: Request duration in milliseconds
            success: Whether the request was successful
            error_message: Error message if request failed
            
        Returns:
            Database row ID of the logged request
        """
        timestamp = datetime.now().isoformat()
        
        # Serialize complex data structures
        headers_json = json.dumps(headers) if headers else None
        
        payload_json = None
        if payload is not None:
            try:
                if isinstance(payload, (dict, list)):
                    payload_json = json.dumps(payload, ensure_ascii=False)
                else:
                    payload_json = str(payload)
            except Exception:
                payload_json = str(payload)
        
        response_json = None
        response_size = 0
        if response_data is not None:
            try:
                if isinstance(response_data, (dict, list)):
                    response_json = json.dumps(response_data, ensure_ascii=False)
                elif isinstance(response_data, str):
                    response_json = response_data
                else:
                    response_json = str(response_data)
                
                response_size = len(response_json.encode('utf-8'))
            except Exception:
                response_json = str(response_data)
                response_size = len(response_json.encode('utf-8'))
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO requests (
                    timestamp, method, url, headers, payload, 
                    status_code, response_data, response_size, 
                    duration_ms, success, error_message
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                timestamp, method, url, headers_json, payload_json,
                status_code, response_json, response_size,
                duration_ms, success, error_message
            ))
            
            row_id = cursor.lastrowid
            conn.commit()
            
            return row_id
    
    def get_recent_requests(self, limit: int = 10) -> list:
        """
        Get recent requests from the log
        
        Args:
            limit: Maximum number of requests to return
            
        Returns:
            List of request dictionaries
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.row_factory = sqlite3.Row
            
            cursor.execute("""
                SELECT * FROM requests 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (limit,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_requests_by_url(self, url_pattern: str, limit: int = 20) -> list:
        """
        Get requests matching a URL pattern
        
        Args:
            url_pattern: URL pattern to match (supports SQL LIKE pattern)
            limit: Maximum number of requests to return
            
        Returns:
            List of request dictionaries
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.row_factory = sqlite3.Row
            
            cursor.execute("""
                SELECT * FROM requests 
                WHERE url LIKE ?
                ORDER BY created_at DESC 
                LIMIT ?
            """, (url_pattern, limit))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_failed_requests(self, limit: int = 20) -> list:
        """
        Get failed requests (status code >= 400 or success = False)
        
        Args:
            limit: Maximum number of requests to return
            
        Returns:
            List of failed request dictionaries
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.row_factory = sqlite3.Row
            
            cursor.execute("""
                SELECT * FROM requests 
                WHERE status_code >= 400 OR success = 0
                ORDER BY created_at DESC 
                LIMIT ?
            """, (limit,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get basic statistics about logged requests
        
        Returns:
            Dictionary with request statistics
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Total requests
            cursor.execute("SELECT COUNT(*) FROM requests")
            total_requests = cursor.fetchone()[0]
            
            # Success/failure counts
            cursor.execute("SELECT COUNT(*) FROM requests WHERE success = 1")
            success_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM requests WHERE success = 0 OR status_code >= 400")
            failed_count = cursor.fetchone()[0]
            
            # Most common endpoints
            cursor.execute("""
                SELECT url, COUNT(*) as count 
                FROM requests 
                GROUP BY url 
                ORDER BY count DESC 
                LIMIT 5
            """)
            top_endpoints = [{"url": row[0], "count": row[1]} for row in cursor.fetchall()]
            
            # Average response time
            cursor.execute("SELECT AVG(duration_ms) FROM requests WHERE duration_ms IS NOT NULL")
            avg_duration = cursor.fetchone()[0]
            
            return {
                "total_requests": total_requests,
                "successful_requests": success_count,
                "failed_requests": failed_count,
                "success_rate": round(success_count / total_requests * 100, 2) if total_requests > 0 else 0,
                "average_duration_ms": round(avg_duration, 2) if avg_duration else None,
                "top_endpoints": top_endpoints
            }
    
    def clear_old_logs(self, days_to_keep: int = 30):
        """
        Clear old log entries
        
        Args:
            days_to_keep: Number of days to keep (older entries will be deleted)
        """
        cutoff_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        cutoff_date = cutoff_date.timestamp() - (days_to_keep * 24 * 60 * 60)
        cutoff_iso = datetime.fromtimestamp(cutoff_date).isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM requests WHERE timestamp < ?", (cutoff_iso,))
            deleted_count = cursor.rowcount
            conn.commit()
            
            return deleted_count
    
    def export_logs(self, output_file: str, limit: Optional[int] = None):
        """
        Export logs to JSON file
        
        Args:
            output_file: Path to output JSON file
            limit: Maximum number of requests to export (None for all)
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.row_factory = sqlite3.Row
            
            if limit:
                cursor.execute("SELECT * FROM requests ORDER BY created_at DESC LIMIT ?", (limit,))
            else:
                cursor.execute("SELECT * FROM requests ORDER BY created_at DESC")
            
            requests = [dict(row) for row in cursor.fetchall()]
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(requests, f, ensure_ascii=False, indent=2)
        
        return len(requests)


# Convenience instance for easy importing
default_logger = RequestLogger()


if __name__ == "__main__":
    # Quick test of the logger
    logger = RequestLogger()
    
    # Test logging a request
    request_id = logger.log_request(
        method="POST",
        url="https://example.com/api/test",
        headers={"Content-Type": "application/json"},
        payload={"test": "data", "user": "張小明"},
        status_code=200,
        response_data={"success": True, "message": "測試成功"},
        duration_ms=150,
        success=True
    )
    
    print(f"✅ Logged request with ID: {request_id}")
    
    # Show recent requests
    recent = logger.get_recent_requests(5)
    print(f"\n📊 Recent requests: {len(recent)}")
    
    for req in recent:
        print(f"  {req['method']} {req['url']} -> {req['status_code']} ({req['duration_ms']}ms)")
    
    # Show stats
    stats = logger.get_stats()
    print(f"\n📈 Statistics:")
    print(f"  Total requests: {stats['total_requests']}")
    print(f"  Success rate: {stats['success_rate']}%")
    if stats['average_duration_ms']:
        print(f"  Average duration: {stats['average_duration_ms']}ms")
    
    print(f"\n💾 Database location: {logger.db_path}")
