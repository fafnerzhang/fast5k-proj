#!/usr/bin/env python3
"""
Registration Scheduler for Fast5K Taiwan Runner Registration
Handles scheduled registration jobs
"""

import threading
import time
from datetime import datetime
from typing import Dict, List, Tuple

from fast5k.config import RegistrationConfig
from fast5k.core.register_runner import TaiwanRunnerRegistration
from fast5k.core.config_manager import ConfigManager
from fast5k.core.job_manager import JobManager


class RegistrationScheduler:
    """Handles scheduled registration jobs"""
    
    def __init__(self, config_manager: ConfigManager, job_manager: JobManager):
        self.config_manager = config_manager
        self.job_manager = job_manager
        self.running_jobs = {}  # job_id -> threading.Thread
        self.stop_flag = threading.Event()
        self.scheduler_thread = None
    
    def start_scheduler(self):
        """Start the background scheduler"""
        if self.scheduler_thread is None or not self.scheduler_thread.is_alive():
            self.stop_flag.clear()
            self.scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
            self.scheduler_thread.start()
    
    def stop_scheduler(self):
        """Stop the background scheduler"""
        self.stop_flag.set()
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
    
    def _scheduler_loop(self):
        """Main scheduler loop"""
        while not self.stop_flag.is_set():
            try:
                self._check_pending_jobs()
                time.sleep(10)  # Check every 10 seconds
            except Exception as e:
                print(f"Scheduler error: {e}")
                time.sleep(30)  # Wait longer on error
    
    def _check_pending_jobs(self):
        """Check for jobs that need to be started"""
        jobs = self.job_manager.get_pending_jobs()
        now = datetime.now()
        
        for job in jobs:
            job_id = job['id']
            scheduled_time = job['scheduled_time']
            
            # If no scheduled time, run immediately
            should_run = scheduled_time is None
            
            # Check if scheduled time has been reached
            if scheduled_time:
                try:
                    target_time = datetime.fromisoformat(scheduled_time.replace('Z', '+00:00'))
                    should_run = now >= target_time
                except ValueError:
                    # Invalid time format, run immediately
                    should_run = True
            
            if should_run and job_id not in self.running_jobs:
                self._start_job(job)
    
    def _start_job(self, job: Dict):
        """Start a registration job"""
        job_id = job['id']
        config_name = job['config_name']
        
        def run_registration():
            try:
                self.job_manager.update_job_status(job_id, 'running')
                
                # Load configuration
                config = self.config_manager.load_config(config_name)
                if not config:
                    raise Exception(f"Configuration '{config_name}' not found")
                
                # Run registration with detailed error capture
                runner = TaiwanRunnerRegistration(enable_logging=True)
                success, detailed_error = self._execute_registration_with_details(runner, config)
                
                if success:
                    result = "Registration completed successfully!"
                    self.job_manager.update_job_status(job_id, 'completed', result)
                else:
                    # Use the detailed error message instead of generic one
                    error_msg = detailed_error or "Registration failed. Unknown error."
                    self.job_manager.update_job_status(job_id, 'failed', None, error_msg)
                    
            except Exception as e:
                error_msg = f"Job execution error: {str(e)}"
                self.job_manager.update_job_status(job_id, 'failed', None, error_msg)
            finally:
                # Remove from running jobs
                if job_id in self.running_jobs:
                    del self.running_jobs[job_id]
        
        # Start job in separate thread
        job_thread = threading.Thread(target=run_registration, daemon=True)
        self.running_jobs[job_id] = job_thread
        job_thread.start()
    
    def _execute_registration_with_details(self, runner: TaiwanRunnerRegistration, config: RegistrationConfig) -> Tuple[bool, str]:
        """Execute the actual registration process and return detailed error information"""
        try:
            # Step 1: Get active event
            active_info = runner.get_active_info()
            if not active_info:
                return False, "No active event available for registration"
            
            # Step 2: Get available groups
            groups = runner.get_groups()
            if not groups:
                return False, "No groups available for registration"
            
            # Step 3: Validate Taiwan ID if needed
            if config.certificate_type == "identity":
                if not runner.validate_taiwan_id(config.certificate_no):
                    return False, f"Invalid Taiwan ID number: {config.certificate_no}"
            
            # Step 4: Check if already registered
            if not runner.check_registration(
                config.certificate_type,
                config.certificate_no,
                config.email
            ):
                return False, f"Already registered with email {config.email} or certificate {config.certificate_no}"
            
            # Step 5: Try to register with groups in preference order
            success, group_details = self._try_register_with_groups_detailed(runner, config, groups)
            if success:
                return True, "Registration successful"
            else:
                return False, group_details
            
        except Exception as e:
            error_msg = f"Registration execution error: {str(e)}"
            print(error_msg)
            return False, error_msg
    
    def _try_register_with_groups_detailed(self, runner: TaiwanRunnerRegistration, config: RegistrationConfig, groups: List[dict]) -> Tuple[bool, str]:
        """Try to register with groups according to preference order with detailed error reporting"""
        group_map = {group["groupName"].replace("組", ""): group for group in groups}
        
        # Track which groups were tried and their status
        group_status_details = []
        available_groups = []
        full_groups = []
        
        for group in groups:
            group_name = group["groupName"]
            if group["status"] == "Full":
                full_groups.append(group_name)
            else:
                available_groups.append(group_name)
        
        # If all groups are full, return specific error
        if not available_groups:
            full_group_list = ", ".join(full_groups)
            return False, f"All groups are full: {full_group_list}"
        
        # Try to register with preferred groups
        attempted_groups = []
        for preferred_group in config.group_preference:
            if preferred_group not in group_map:
                continue
                
            group = group_map[preferred_group]
            group_name = group["groupName"]
            
            attempted_groups.append(preferred_group)
            
            # Skip full groups
            if group["status"] == "Full":
                group_status_details.append(f"{group_name}: Full")
                continue
            
            # Try to register with this group
            try:
                registration_data = config.to_registration_dict(group["groupId"])
                if runner.register_user(registration_data):
                    return True, f"Successfully registered with {group_name}"
                else:
                    group_status_details.append(f"{group_name}: Registration failed")
            except Exception as e:
                group_status_details.append(f"{group_name}: Error - {str(e)}")
        
        # If we get here, registration failed with all attempted groups
        if group_status_details:
            details = "; ".join(group_status_details)
            return False, f"Registration failed with all attempted groups ({', '.join(attempted_groups)}). Details: {details}"
        else:
            return False, f"No matching groups found for preferences: {', '.join(config.group_preference)}"
    
    def schedule_immediate(self, config_name: str) -> int:
        """Schedule immediate registration"""
        return self.job_manager.create_job(config_name)
    
    def schedule_at_time(self, config_name: str, target_time: str) -> int:
        """Schedule registration at specific time"""
        return self.job_manager.create_job(config_name, target_time)
