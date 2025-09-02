#!/usr/bin/env python3
"""
Gradio Web Interface for Fast5K Taiwan Runner Registration
Supports multiple user configurations, validation, scheduling, and monitoring
"""

import gradio as gr
from datetime import datetime, timedelta
from typing import Tuple

# Import our Fast5K components
from fast5k.core.register_runner import TaiwanRunnerRegistration
from fast5k.config import RegistrationConfig, validate_config_fields
from fast5k.utils import RequestLogger
from fast5k.core import ConfigManager, JobManager, RegistrationScheduler
from fast5k.ui import convert_utc_to_local, translate_relationship_to_chinese, get_cities_and_districts, format_job_result

# Global instances
config_manager = ConfigManager()
job_manager = JobManager()
scheduler = RegistrationScheduler(config_manager, job_manager)
scheduler.start_scheduler()


def validate_user_config(name: str, email: str, certificate_no: str, mobile: str, 
                        city: str, district: str, address: str, 
                        emergency_contact: str, emergency_tel: str) -> Tuple[bool, str]:
    """Validate user configuration and return (is_valid, message)"""
    if not name or not name.strip():
        return False, "❌ Name is required"
    
    if not email or "@" not in email:
        return False, "❌ Valid email is required"
    
    if not certificate_no or len(certificate_no) != 10:
        return False, "❌ Certificate number must be 10 characters"
    
    if not mobile or len(mobile) < 8:
        return False, "❌ Valid mobile number is required"
    
    if not city or not district or not address:
        return False, "❌ Complete address is required"
    
    if not emergency_contact or not emergency_tel:
        return False, "❌ Emergency contact information is required"
    
    # Create a test config for validation
    try:
        test_config = RegistrationConfig(
            name=name,
            email=email,
            certificate_no=certificate_no,
            mobile=mobile,
            city=city,
            district=district,
            address=address,
            emergency_contact=emergency_contact,
            emergency_tel=emergency_tel
        )
        
        # Field validation
        field_issues = validate_config_fields(test_config)
        if field_issues:
            return False, f"❌ Configuration issues:\n" + "\n".join(f"• {issue}" for issue in field_issues)
        
        # API validation
        runner = TaiwanRunnerRegistration(enable_logging=False)
        registration_data = test_config.to_registration_dict("dummy-group-id")
        validation_errors = runner.validate_all_fields(registration_data)
        
        if validation_errors:
            error_msgs = [f"• {field}: {error}" for field, error in validation_errors.items()]
            return False, f"❌ API validation failed:\n" + "\n".join(error_msgs)
        
        return True, "✅ Configuration is valid!"
        
    except Exception as e:
        return False, f"❌ Validation error: {str(e)}"


def validate_user_config_for_gradio(name: str, email: str, certificate_no: str, mobile: str, 
                                   city: str, district: str, address: str, 
                                   emergency_contact: str, emergency_tel: str) -> str:
    """Wrapper for validate_user_config that returns only the message string for Gradio Markdown component"""
    is_valid, message = validate_user_config(name, email, certificate_no, mobile, 
                                            city, district, address, emergency_contact, emergency_tel)
    return message


def save_user_config(config_name: str, name: str, sex: str, birthday: str,
                     certificate_type: str, certificate_no: str, mobile: str, tel: str,
                     city: str, district: str, address: str, email: str,
                     emergency_contact: str, emergency_tel: str, emergency_relationship: str,
                     group_pref_str: str) -> str:
    """Save user configuration"""
    if not config_name or not config_name.strip():
        return "❌ Configuration name is required"
    
    # Parse group preference
    group_preference = [g.strip().upper() for g in group_pref_str.split(',') if g.strip()]
    if not group_preference:
        group_preference = ['A', 'B', 'C', 'D', 'E']
    
    try:
        config = RegistrationConfig(
            name=name,
            sex=sex,
            birthday=birthday,
            certificate_type=certificate_type,
            certificate_no=certificate_no,
            mobile=mobile,
            tel=tel,
            city=city,
            district=district,
            address=address,
            email=email,
            emergency_contact=emergency_contact,
            emergency_tel=emergency_tel,
            emergency_relationship=emergency_relationship,
            group_preference=group_preference
        )
        
        if config_manager.save_config(config_name, config):
            return f"✅ Configuration '{config_name}' saved successfully!"
        else:
            return f"❌ Failed to save configuration '{config_name}'"
            
    except Exception as e:
        return f"❌ Error saving configuration: {str(e)}"


def load_user_config(config_name: str) -> Tuple:
    """Load user configuration and return form values"""
    if not config_name:
        # Return empty form with default city/district
        cities, districts_by_city = get_cities_and_districts()
        default_city = "新北市"
        default_districts = districts_by_city.get(cities.index(default_city) if default_city in cities else 0, [])
        default_district = default_districts[0] if default_districts else ""
        
        return ("", "man", "1990-1-1", "identity", "", "", "", 
                default_city, gr.Dropdown(choices=default_districts, value=default_district), "", "", "", "", "父母", "A,B,C,D,E")
    
    config = config_manager.load_config(config_name)
    if not config:
        cities, districts_by_city = get_cities_and_districts()
        default_city = "新北市"
        default_districts = districts_by_city.get(cities.index(default_city) if default_city in cities else 0, [])
        default_district = default_districts[0] if default_districts else ""
        
        return ("", "man", "1990-1-1", "identity", "", "", "", 
                default_city, gr.Dropdown(choices=default_districts, value=default_district), "", "", "", "", "父母", "A,B,C,D,E")
    
    # Update district dropdown for the loaded city
    cities, districts_by_city = get_cities_and_districts()
    if config.city in cities:
        city_index = cities.index(config.city)
        available_districts = districts_by_city.get(city_index, [])
        district_dropdown = gr.Dropdown(choices=available_districts, value=config.district if config.district in available_districts else "")
    else:
        district_dropdown = gr.Dropdown(choices=[], value="")
    
    return (
        config.name,
        config.sex,
        config.birthday,
        config.certificate_type,
        config.certificate_no,
        config.mobile,
        config.tel,
        config.city,
        district_dropdown,
        config.address,
        config.email,
        config.emergency_contact,
        config.emergency_tel,
        translate_relationship_to_chinese(config.emergency_relationship),
        ",".join(config.group_preference)
    )


def get_config_list() -> gr.Dropdown:
    """Get updated configuration list for dropdown"""
    configs = config_manager.list_configs()
    return gr.Dropdown(choices=[""] + configs, value="", label="Select Configuration")


def update_districts(city: str):
    """Update district dropdown based on selected city"""
    try:
        cities, districts_by_city = get_cities_and_districts()
        if not city or city not in cities:
            return gr.Dropdown(choices=[], value="", label="District (鄉鎮市區)")
        
        city_index = cities.index(city)
        districts = districts_by_city.get(city_index, [])
        return gr.Dropdown(choices=districts, value="", label="District (鄉鎮市區)")
    except Exception as e:
        print(f"Error updating districts: {e}")
        return gr.Dropdown(choices=[], value="", label="District (鄉鎮市區)")


def delete_user_config(config_name: str) -> Tuple[str, gr.Dropdown]:
    """Delete user configuration"""
    if not config_name:
        return "❌ Please select a configuration to delete", get_config_list()
    
    if config_manager.delete_config(config_name):
        return f"✅ Configuration '{config_name}' deleted successfully!", get_config_list()
    else:
        return f"❌ Failed to delete configuration '{config_name}'", get_config_list()


def schedule_registration(config_name: str, schedule_time: str) -> str:
    """Schedule a registration job"""
    print(f"DEBUG: schedule_registration called with config_name='{config_name}', schedule_time='{schedule_time}'")
    
    if not config_name or config_name.strip() == "":
        available_configs = config_manager.list_configs()
        print(f"DEBUG: Available configurations: {available_configs}")
        return f"❌ Please select a configuration. Available: {', '.join(available_configs) if available_configs else 'None found'}"
    
    config = config_manager.load_config(config_name)
    if not config:
        return f"❌ Configuration '{config_name}' not found"
    
    try:
        target_time = None
        if schedule_time and schedule_time.strip():
            # Parse time - support various formats
            time_str = schedule_time.strip()
            now = datetime.now()
            
            if ":" in time_str and "-" not in time_str:
                # Time only format: "HH:MM" or "HH:MM:SS"
                if len(time_str.split(':')) == 2:
                    time_str += ":00"
                time_part = datetime.strptime(time_str, "%H:%M:%S").time()
                target_dt = datetime.combine(now.date(), time_part)
                
                # If time has passed today, schedule for tomorrow
                if target_dt <= now:
                    target_dt += timedelta(days=1)
            else:
                # Full datetime format
                target_dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
            
            target_time = target_dt.isoformat()
        
        job_id = scheduler.schedule_at_time(config_name, target_time) if target_time else scheduler.schedule_immediate(config_name)
        
        if job_id > 0:
            if target_time:
                return f"✅ Registration scheduled for {config_name} at {target_time}"
            else:
                return f"✅ Registration queued for {config_name} (immediate execution)"
        else:
            return "❌ Failed to schedule registration"
            
    except ValueError as e:
        return f"❌ Invalid time format: {e}\nSupported formats: 'HH:MM', 'HH:MM:SS', 'YYYY-MM-DD HH:MM:SS'"
    except Exception as e:
        return f"❌ Scheduling error: {str(e)}"


def get_job_status() -> str:
    """Get current job status and history with detailed individual results"""
    jobs = job_manager.get_jobs(30)  # Increased to show more history
    
    if not jobs:
        return "📭 No registration jobs found"
    
    status_text = "## 📊 Registration Job Status & Individual Results\n\n"
    
    # Group by status
    pending_jobs = [j for j in jobs if j['status'] == 'pending']
    running_jobs = [j for j in jobs if j['status'] == 'running']
    completed_jobs = [j for j in jobs if j['status'] == 'completed']
    failed_jobs = [j for j in jobs if j['status'] == 'failed']
    
    # Show individual job results with detailed formatting
    if running_jobs:
        status_text += "### 🟡 Currently Running Jobs\n"
        for job in running_jobs:
            status_text += format_job_result(job) + "\n"
        status_text += "\n"
    
    if pending_jobs:
        status_text += "### ⏳ Pending Jobs\n"
        for job in pending_jobs:
            status_text += format_job_result(job) + "\n"
        status_text += "\n"
    
    if completed_jobs:
        status_text += "### ✅ Recently Completed Jobs\n"
        for job in completed_jobs[:8]:  # Show more completed jobs
            status_text += format_job_result(job) + "\n"
        if len(completed_jobs) > 8:
            status_text += f"... and {len(completed_jobs) - 8} more completed jobs\n"
        status_text += "\n"
    
    if failed_jobs:
        status_text += "### ❌ Failed Jobs (Detailed Analysis)\n"
        for job in failed_jobs[:10]:  # Show more failed jobs for analysis
            status_text += format_job_result(job) + "\n"
        if len(failed_jobs) > 10:
            status_text += f"... and {len(failed_jobs) - 10} more failed jobs\n"
        status_text += "\n"
    
    # Enhanced summary with failure analysis
    total_jobs = len(jobs)
    success_count = len(completed_jobs)
    failure_count = len(failed_jobs)
    success_rate = (success_count / (success_count + failure_count) * 100) if (success_count + failure_count) > 0 else 0
    
    status_text += "---\n"
    status_text += f"**📈 Overall Summary:** {total_jobs} total jobs | "
    status_text += f"✅ {success_count} successful | ❌ {failure_count} failed | "
    status_text += f"🟡 {len(running_jobs)} running | ⏳ {len(pending_jobs)} pending\n"
    
    if success_count + failure_count > 0:
        status_text += f"**Success Rate:** {success_rate:.1f}%\n"
    
    # Failure pattern analysis
    if failed_jobs:
        failure_reasons = {}
        for job in failed_jobs:
            if job['error_message']:
                error = job['error_message'].lower()
                if "group" in error and "full" in error:
                    failure_reasons['Groups Full'] = failure_reasons.get('Groups Full', 0) + 1
                elif "already registered" in error:
                    failure_reasons['Already Registered'] = failure_reasons.get('Already Registered', 0) + 1
                elif "validation" in error:
                    failure_reasons['Validation Error'] = failure_reasons.get('Validation Error', 0) + 1
                elif "network" in error or "connection" in error:
                    failure_reasons['Network Issue'] = failure_reasons.get('Network Issue', 0) + 1
                elif "timeout" in error:
                    failure_reasons['Timeout'] = failure_reasons.get('Timeout', 0) + 1
                else:
                    failure_reasons['Other'] = failure_reasons.get('Other', 0) + 1
        
        if failure_reasons:
            status_text += f"\n**🔍 Common Failure Reasons:**\n"
            for reason, count in sorted(failure_reasons.items(), key=lambda x: x[1], reverse=True):
                status_text += f"- {reason}: {count} occurrences\n"
    
    return status_text


def get_request_logs() -> str:
    """Get recent HTTP request logs"""
    try:
        logger = RequestLogger()
        recent_requests = logger.get_recent_requests(10)
        
        if not recent_requests:
            return "📭 No HTTP requests logged yet"
        
        logs_text = "## 📡 Recent HTTP Requests\n\n"
        
        for req in recent_requests:
            timestamp = req['timestamp'][:19]
            success_icon = "✅" if req['success'] else "❌"
            duration = f"({req['duration_ms']}ms)" if req['duration_ms'] else ""
            
            logs_text += f"**{success_icon} [{timestamp}]** `{req['method']} {req['url']}`\n"
            logs_text += f"Status: {req['status_code']} {duration}\n"
            
            if req['method'] == 'POST' and req['payload']:
                payload_preview = req['payload'][:100] + "..." if len(req['payload']) > 100 else req['payload']
                logs_text += f"Payload: `{payload_preview}`\n"
            
            if req['error_message']:
                logs_text += f"⚠️ Error: {req['error_message']}\n"
            
            logs_text += "\n"
        
        # Add statistics
        stats = logger.get_stats()
        logs_text += f"**Statistics:** {stats['total_requests']} total | {stats['success_rate']}% success"
        if stats['average_duration_ms']:
            logs_text += f" | {stats['average_duration_ms']:.1f}ms avg"
        
        return logs_text
        
    except Exception as e:
        return f"❌ Error loading logs: {str(e)}"


# Create Gradio interface
def create_gradio_app():
    """Create the Gradio web interface"""
    
    with gr.Blocks(title="Fast5K Taiwan Runner Registration", theme=gr.themes.Soft()) as app:
        gr.Markdown("# 🏃‍♂️ Fast5K Taiwan Runner Registration System")
        gr.Markdown("Web interface for managing multiple registration configurations and scheduling automated registrations")
        
        with gr.Tabs():
            # Configuration Management Tab
            with gr.TabItem("⚙️ Configuration Management"):
                gr.Markdown("## Create and Manage Registration Configurations")
                
                with gr.Row():
                    with gr.Column(scale=2):
                        # Configuration selector and management
                        config_dropdown = gr.Dropdown(
                            choices=[""] + config_manager.list_configs(),
                            label="Select Configuration",
                            value=""
                        )
                        
                        with gr.Row():
                            load_btn = gr.Button("📂 Load Config", variant="secondary")
                            delete_btn = gr.Button("🗑️ Delete Config", variant="stop")
                            refresh_btn = gr.Button("🔄 Refresh List", variant="secondary")
                    
                    with gr.Column(scale=1):
                        config_status = gr.Markdown("Select or create a configuration")
                
                gr.Markdown("### Configuration Details")
                
                with gr.Row():
                    config_name_input = gr.Textbox(label="Configuration Name", placeholder="e.g., My Registration")
                    
                with gr.Row():
                    with gr.Column():
                        name_input = gr.Textbox(label="Name (姓名)", placeholder="張小明")
                        sex_input = gr.Dropdown(["man", "woman"], label="Gender (性別)", value="man")
                        birthday_input = gr.Textbox(label="Birthday (生日)", value="1990-1-1", placeholder="YYYY-M-D")
                    
                    with gr.Column():
                        cert_type_input = gr.Dropdown(["identity", "other"], label="Certificate Type", value="identity")
                        cert_no_input = gr.Textbox(label="Certificate Number (身分證字號)", placeholder="A123456789")
                        mobile_input = gr.Textbox(label="Mobile (手機)", placeholder="0912345678")
                        tel_input = gr.Textbox(label="Landline (市話)", placeholder="Optional")
                
                with gr.Row():
                    with gr.Column():
                        cities, districts_by_city = get_cities_and_districts()
                        city_input = gr.Dropdown(choices=cities, label="City (城市)", value="新北市")
                        district_input = gr.Dropdown(choices=districts_by_city.get(1, []), label="District (鄉鎮市區)", value="板橋區")
                        address_input = gr.Textbox(label="Address (地址)", value="中山路一段88號")
                    
                    with gr.Column():
                        email_input = gr.Textbox(label="Email (電子郵件)", placeholder="user@example.com")
                        emergency_contact_input = gr.Textbox(label="Emergency Contact (緊急聯絡人)", placeholder="林春嬌")
                        emergency_tel_input = gr.Textbox(label="Emergency Phone (緊急聯絡人電話)", placeholder="0987654321")
                        emergency_rel_input = gr.Dropdown(["父母", "配偶", "子女", "兄弟姐妹", "親戚", "朋友", "同事", "其他"], label="Relationship (關係)", value="父母")
                
                with gr.Row():
                    group_pref_input = gr.Textbox(
                        label="Group Preference (組別偏好)", 
                        value="A,B,C,D,E",
                        placeholder="A,B,C,D,E (comma-separated)"
                    )
                
                with gr.Row():
                    validate_btn = gr.Button("🔍 Validate Configuration", variant="secondary")
                    save_btn = gr.Button("💾 Save Configuration", variant="primary")
                
                validation_output = gr.Markdown()
                
                # Event handlers for configuration management
                def refresh_dropdown():
                    return gr.Dropdown(choices=[""] + config_manager.list_configs(), value="")
                
                # City change handler
                city_input.change(update_districts, inputs=city_input, outputs=district_input)
                
                refresh_btn.click(refresh_dropdown, outputs=config_dropdown)
                
                load_btn.click(
                    load_user_config,
                    inputs=config_dropdown,
                    outputs=[name_input, sex_input, birthday_input, cert_type_input, cert_no_input,
                            mobile_input, tel_input, city_input, district_input, address_input,
                            email_input, emergency_contact_input, emergency_tel_input, 
                            emergency_rel_input, group_pref_input]
                )
                
                delete_btn.click(
                    delete_user_config,
                    inputs=config_dropdown,
                    outputs=[config_status, config_dropdown]
                )
                
                validate_btn.click(
                    validate_user_config_for_gradio,
                    inputs=[name_input, email_input, cert_no_input, mobile_input, 
                           city_input, district_input, address_input, 
                           emergency_contact_input, emergency_tel_input],
                    outputs=validation_output
                )
                
                save_btn.click(
                    save_user_config,
                    inputs=[config_name_input, name_input, sex_input, birthday_input,
                           cert_type_input, cert_no_input, mobile_input, tel_input,
                           city_input, district_input, address_input, email_input,
                           emergency_contact_input, emergency_tel_input, emergency_rel_input,
                           group_pref_input],
                    outputs=config_status
                )
            
            # Scheduling Tab
            with gr.TabItem("⏰ Registration Scheduling"):
                gr.Markdown("## Schedule Registration Jobs")
                gr.Markdown("🔄 **Smart refresh** - Updates only when configuration list changes")
                
                with gr.Row():
                    schedule_config_dropdown = gr.Dropdown(
                        choices=[""] + config_manager.list_configs(),
                        label="Select Configuration for Registration", 
                        value="",
                        allow_custom_value=False
                    )
                
                with gr.Row():
                    schedule_time_input = gr.Textbox(
                        label="Schedule Time (Optional)", 
                        placeholder="Leave empty for immediate, or use: 09:00, 09:30:00, 2025-12-25 09:00:00",
                        value=""
                    )
                
                with gr.Row():
                    schedule_now_btn = gr.Button("🚀 Register Now", variant="primary")
                    schedule_btn = gr.Button("⏰ Schedule Registration", variant="secondary")
                
                schedule_output = gr.Markdown()
                
                # Auto-refresh schedule dropdown function with change detection
                last_configs_hash = {"value": None}
                
                def refresh_schedule_dropdown(current_value=""):
                    configs = config_manager.list_configs()
                    configs_hash = hash(tuple(configs))  # Create hash to detect changes
                    
                    # Only update if configs have changed
                    if last_configs_hash["value"] != configs_hash:
                        last_configs_hash["value"] = configs_hash
                        print(f"DEBUG: Config list changed, refreshing dropdown with: {configs}, preserving value: {current_value}")
                        # Always include empty option at the beginning
                        choices = [""] + configs
                        # Preserve current selection if it's still valid, otherwise reset to empty
                        preserved_value = current_value if current_value in choices else ""
                        return gr.Dropdown(choices=choices, value=preserved_value)
                    else:
                        # No change, return current dropdown as-is
                        return gr.update()
                
                # Use gr.Timer but check every 5 seconds instead of every second
                schedule_refresh_timer = gr.Timer(value=5.0)  # Check every 5 seconds
                schedule_refresh_timer.tick(
                    refresh_schedule_dropdown,
                    inputs=schedule_config_dropdown,
                    outputs=schedule_config_dropdown
                )
                
                # Initial load of schedule dropdown
                app.load(lambda: refresh_schedule_dropdown(""), outputs=schedule_config_dropdown)
                
                # Scheduling event handlers
                schedule_now_btn.click(
                    lambda config_name: schedule_registration(config_name, ""),
                    inputs=schedule_config_dropdown,
                    outputs=schedule_output
                )
                
                schedule_btn.click(
                    schedule_registration,
                    inputs=[schedule_config_dropdown, schedule_time_input],
                    outputs=schedule_output
                )
            
            # Monitoring Tab
            with gr.TabItem("📊 Monitoring & Status"):
                gr.Markdown("## Job Status and Request Logs")
                gr.Markdown("🔄 **Smart refresh** - Auto-checks every 5 seconds, updates only when data changes")
                
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### Job Status")
                        job_status_display = gr.Markdown(get_job_status())
                    
                    with gr.Column():
                        gr.Markdown("### HTTP Request Logs")
                        logs_display = gr.Markdown(get_request_logs())
                
                # Smart refresh system - only updates on actual changes
                last_status = {"value": ""}
                last_logs = {"value": ""}
                
                def smart_refresh():
                    """Only refresh if content actually changed"""
                    current_status = get_job_status()
                    current_logs = get_request_logs()
                    
                    status_changed = last_status["value"] != current_status
                    logs_changed = last_logs["value"] != current_logs
                    
                    # Update stored values
                    last_status["value"] = current_status
                    last_logs["value"] = current_logs
                    
                    if status_changed:
                        print("DEBUG: Job status changed")
                    if logs_changed:
                        print("DEBUG: Request logs changed")
                    
                    # Always return current data on first load, then only on changes
                    return current_status, current_logs
                
                # Manual refresh button (visible)
                manual_refresh_btn = gr.Button("🔄 Refresh Status", variant="secondary")
                manual_refresh_btn.click(smart_refresh, outputs=[job_status_display, logs_display])
                
                # Background timer for automatic checking (but only updates when changed)
                def background_check():
                    """Check in background and trigger update only if needed"""
                    current_status = get_job_status()
                    current_logs = get_request_logs()
                    
                    # Only trigger update if something actually changed
                    if (last_status["value"] != current_status or 
                        last_logs["value"] != current_logs):
                        return smart_refresh()
                    else:
                        # No change - return no-op
                        return gr.update(), gr.update()
                
                # Timer checks every 5 seconds but only updates on changes
                refresh_timer = gr.Timer(value=5.0)  # Check every 5 seconds
                refresh_timer.tick(background_check, outputs=[job_status_display, logs_display])
                
                # Initial load
                app.load(smart_refresh, outputs=[job_status_display, logs_display])
        
        gr.Markdown("---")
        gr.Markdown("💡 **Tips:** Save configurations first, then schedule registrations. The interface automatically updates when there are changes to job status or configurations.")
    
    return app


if __name__ == "__main__":
    app = create_gradio_app()
    
    print("🚀 Starting Fast5K Registration Web Interface...")
    print(f"📁 Configurations stored in: {config_manager.db_path}")
    print(f"📊 Registration jobs stored in: {job_manager.db_path}")
    print(f"📡 Request logs stored in: storage/logs/requests.db")
    
    try:
        app.launch(
            server_name="0.0.0.0",  # Allow external connections
            server_port=7860,
            share=False,  # Set to True to create public link
            show_error=True
        )
    except KeyboardInterrupt:
        print("\n⏹️ Stopping scheduler and web interface...")
        scheduler.stop_scheduler()
        print("✅ Shutdown complete")
