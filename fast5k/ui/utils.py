#!/usr/bin/env python3
"""
UI Utilities for Fast5K Taiwan Runner Registration Gradio Interface
"""

from datetime import datetime, timezone
from typing import Dict

from fast5k.core.register_runner import TaiwanRunnerRegistration


def convert_utc_to_local(utc_time_str: str) -> str:
    """Convert UTC timestamp string to local timezone string"""
    if not utc_time_str:
        return "Unknown time"
    
    try:
        # Parse the UTC timestamp (SQLite CURRENT_TIMESTAMP format)
        utc_dt = datetime.fromisoformat(utc_time_str.replace('Z', '+00:00'))
        
        # Convert to local timezone
        local_dt = utc_dt.replace(tzinfo=timezone.utc).astimezone()
        
        # Format as readable local time
        return local_dt.strftime("%Y-%m-%d %H:%M:%S %Z")
    except (ValueError, AttributeError) as e:
        print(f"Error converting timestamp '{utc_time_str}': {e}")
        return utc_time_str  # Return original if conversion fails


def translate_relationship_to_chinese(relationship: str) -> str:
    """Translate English relationship terms to Chinese (for backward compatibility)"""
    translation_map = {
        "parent": "父母",
        "spouse": "配偶", 
        "sibling": "兄弟姐妹",
        "friend": "朋友",
        "other": "其他",
        "child": "子女",
        "relative": "親戚",
        "colleague": "同事"
    }
    return translation_map.get(relationship, relationship)


def get_cities_and_districts():
    """Get Taiwan cities and districts data from register_runner"""
    try:
        runner = TaiwanRunnerRegistration(enable_logging=False)
        cities, districts_by_city = runner.get_taiwan_administrative_data()
        return cities, districts_by_city
    except Exception as e:
        print(f"Error getting city/district data: {e}")
        # Fallback to basic data
        return ["新北市", "台北市", "桃園市"], {0: ["板橋區", "中正區"], 1: ["中正區", "大同區"], 2: ["桃園區", "中壢區"]}


def format_job_result(job: Dict) -> str:
    """Format individual job result with detailed information"""
    job_info = f"**{job['config_name']}** (ID: {job['id']})"
    
    if job['status'] == 'pending':
        scheduled = job['scheduled_time'] or 'ASAP'
        return f"- {job_info} - ⏳ Scheduled: {scheduled}"
    
    elif job['status'] == 'running':
        started_time = convert_utc_to_local(job['started_at'])
        return f"- {job_info} - 🟡 Started: {started_time}"
    
    elif job['status'] == 'completed':
        completed_time = convert_utc_to_local(job['completed_at'])
        result_line = f"- {job_info} - ✅ Completed: {completed_time}"
        if job['result']:
            # Parse result for specific success details
            result_msg = job['result']
            if "successfully" in result_msg.lower():
                result_line += f"\n  🎉 **Success:** {result_msg}"
            else:
                result_line += f"\n  📝 **Result:** {result_msg}"
        return result_line
    
    elif job['status'] == 'failed':
        failed_time = convert_utc_to_local(job['completed_at'])
        result_line = f"- {job_info} - ❌ Failed: {failed_time}"
        
        # Show specific failure reasons
        if job['error_message']:
            error_msg = job['error_message']
            
            # Categorize common failure types
            if "group" in error_msg.lower() and "full" in error_msg.lower():
                result_line += f"\n  🚫 **Reason:** All groups are full"
            elif "already registered" in error_msg.lower():
                result_line += f"\n  ⚠️ **Reason:** Already registered for this event"
            elif "validation" in error_msg.lower():
                result_line += f"\n  📋 **Reason:** Data validation failed"
            elif "network" in error_msg.lower() or "connection" in error_msg.lower():
                result_line += f"\n  🌐 **Reason:** Network/connection issue"
            elif "timeout" in error_msg.lower():
                result_line += f"\n  ⏰ **Reason:** Request timeout"
            elif "configuration" in error_msg.lower() and "not found" in error_msg.lower():
                result_line += f"\n  ⚙️ **Reason:** Configuration missing"
            else:
                result_line += f"\n  ⚠️ **Error:** {error_msg}"
        
        # Show additional details if available
        if job['result']:
            result_line += f"\n  📝 **Details:** {job['result']}"
            
        return result_line
    
    return f"- {job_info} - ❓ Unknown status"
