#!/usr/bin/env python3
"""
Enhanced Taiwan Runner Registration Script with Click CLI
"""

import click
from typing import List, Optional
from datetime import datetime, timedelta
import time

# Handle relative imports when running as script vs module
try:
    from .core.register_runner import TaiwanRunnerRegistration
    from .config import RegistrationConfig, get_user_config, validate_config_fields
    from .utils import RequestLogger
except ImportError:
    # When running as script directly
    from core.register_runner import TaiwanRunnerRegistration
    from config import RegistrationConfig, get_user_config, validate_config_fields
    from utils import RequestLogger


def get_default_config() -> RegistrationConfig:
    """Get default registration configuration"""
    return RegistrationConfig()  # Use default values from dataclass


def get_config_from_file() -> RegistrationConfig:
    """Get configuration from config.py file"""
    return get_user_config()


    def wait_if_scheduled(self) -> bool:
        """Wait until start time if specified"""
        if self.start_time:
            return wait_until_time(self.start_time)
        return True  # No waiting needed if start_time is not set


def wait_until_time(target_time_str: str) -> bool:
    """
    Wait until the specified time is reached
    
    Args:
        target_time_str: Time string in format "YYYY-MM-DD HH:MM:SS" or "HH:MM:SS" (for today)
    
    Returns:
        True if successfully waited until time, False if error
    """
    try:
        # Parse the time string
        now = datetime.now()
        
        if len(target_time_str.split()) == 2:
            # Full datetime format: "YYYY-MM-DD HH:MM:SS"
            target_time = datetime.strptime(target_time_str, "%Y-%m-%d %H:%M:%S")
        elif ":" in target_time_str:
            # Time only format: "HH:MM:SS" or "HH:MM" - assume today's date
            time_formats = ["%H:%M:%S", "%H:%M"]
            target_time = None
            for fmt in time_formats:
                try:
                    time_part = datetime.strptime(target_time_str, fmt).time()
                    target_time = datetime.combine(now.date(), time_part)
                    break
                except ValueError:
                    continue
            
            if target_time is None:
                raise ValueError("Invalid time format")
                
            # If the target time is in the past today, assume tomorrow
            if target_time <= now:
                target_time += timedelta(days=1)
        else:
            raise ValueError("Invalid datetime format")
        
        time_diff = (target_time - now).total_seconds()
        
        if time_diff <= 0:
            print(f"⏰ Target time {target_time.strftime('%Y-%m-%d %H:%M:%S')} has already passed")
            return True
        
        print(f"⏰ Current time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎯 Target time: {target_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"⏳ Waiting {int(time_diff)} seconds ({time_diff/60:.1f} minutes)...")
        print()
        
        # Wait with progress updates
        remaining = time_diff
        while remaining > 0:
            if remaining > 60:
                # Show updates every 30 seconds for long waits
                sleep_time = min(30, remaining)
                time.sleep(sleep_time)
                remaining -= sleep_time
                minutes_left = remaining / 60
                print(f"⏳ {minutes_left:.1f} minutes remaining...")
            else:
                # Show countdown for final minute
                print(f"⏳ {int(remaining)} seconds remaining...")
                time.sleep(min(1, remaining))
                remaining -= 1
        
        print(f"🚀 Target time reached! Starting registration at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        return True
        
    except ValueError as e:
        print(f"❌ Error parsing time: {e}")
        print("💡 Supported formats:")
        print("   - Full datetime: '2025-01-15 09:00:00'")
        print("   - Time only: '09:00:00' or '09:00' (assumes today, or tomorrow if time has passed)")
        return False
    except Exception as e:
        print(f"❌ Unexpected error waiting for time: {e}")
        return False


def try_register_with_group_preference(runner: TaiwanRunnerRegistration, config: RegistrationConfig, 
                                       groups: List[dict], ignore_full: bool = False) -> bool:
    """
    Try to register with groups according to preference order
    
    Args:
        runner: TaiwanRunnerRegistration instance
        config: Registration configuration
        groups: List of available groups from API
        ignore_full: Whether to ignore full status for testing
    
    Returns:
        True if registration successful, False otherwise
    """
    # Create mapping from group name to group data
    group_map = {}
    for group in groups:
        # Extract group letter (A, B, C, D, E) from group name like "A組", "B組"
        group_letter = group["groupName"].replace("組", "")
        group_map[group_letter] = group
    
    print(f"Available groups: {list(group_map.keys())}")
    print(f"Preference order: {config.group_preference}")
    print()
    
    # Try each group in preference order
    for preferred_group in config.group_preference:
        if preferred_group not in group_map:
            print(f"⚠️  Group {preferred_group} not found, skipping...")
            continue
            
        group = group_map[preferred_group]
        
        # Skip full groups unless ignore_full is True
        if not ignore_full and group["status"] == "Full":
            print(f"⚠️  Group {group['groupName']} is full, trying next...")
            continue
        
        print(f"🎯 Trying to register for group: {group['groupName']} (Status: {group['status']})")
        
        # Prepare registration data for this group
        registration_data = config.to_registration_dict(group["groupId"])
        
        # Try to register with this group
        print(f"📤 Submitting registration for {group['groupName']}...")
        success = runner.register_user(registration_data)
        
        if success:
            print(f"✅ Successfully registered for group {group['groupName']}!")
            return True
        else:
            print(f"❌ Registration failed for group {group['groupName']}, trying next...")
            print()
    
    # If we get here, no groups worked
    print("❌ Failed to register for any preferred groups")
    return False


def register_user_with_config(config: RegistrationConfig, ignore_full: bool = False, skip_validation: bool = False) -> bool:
    """
    Register user with given configuration
    
    Args:
        config: Registration configuration
        ignore_full: Whether to ignore full group status for testing
        skip_validation: Whether to skip field validation (for internal use)
    
    Returns:
        True if registration successful, False otherwise
    """
    runner = TaiwanRunnerRegistration()
    
    # Step 0: Validate configuration first (unless skipped)
    if not skip_validation:
        print("🔍 Validating configuration...")
        registration_data_for_validation = config.to_registration_dict("dummy-group-id")
        validation_errors = runner.validate_all_fields(registration_data_for_validation)
        
        if validation_errors:
            print("❌ Configuration validation failed:")
            for field, error in validation_errors.items():
                print(f"  🚫 {field}: {error}")
            print()
            print("📝 Please fix the above errors and try again.")
            print("Use 'python main.py validate' to check your configuration.")
            return False
        print("✅ Configuration validation passed")
        print()
    
    # Step 1: Get active event
    print("🔍 Getting active event information...")
    active_info = runner.get_active_info()
    if not active_info:
        print("❌ No active event found")
        return False
    
    print(f"✅ Found active event (ID: {runner.active_id})")
    
    # Step 2: Get available groups
    print("🔍 Getting available groups...")
    groups = runner.get_groups()
    if not groups:
        print("❌ No groups found")
        return False
    
    # Step 3: Validate Taiwan ID if needed (this is API-level validation)
    if config.certificate_type == "identity":
        print("🔍 Validating Taiwan ID...")
        if not runner.validate_taiwan_id(config.certificate_no):
            print("❌ Invalid Taiwan ID")
            return False
        print("✅ Taiwan ID validation passed")
    
    # Step 4: Check if already registered
    print("🔍 Checking existing registration...")
    if not runner.check_registration(
        config.certificate_type,
        config.certificate_no,
        config.email
    ):
        print("❌ Registration check failed - you may already be registered")
        return False
    print("✅ Registration check passed")
    print()
    
    # Step 5: Try to register with groups in preference order
    print("🎯 Starting registration attempts...")
    success = try_register_with_group_preference(runner, config, groups, ignore_full)
    
    return success


@click.group()
def cli():
    """Taiwan Runner Registration CLI Tool"""
    pass


@cli.command("run-config")
@click.option('--ignore-full', is_flag=True, help='Ignore full group status for testing')
@click.option('--skip-validation', is_flag=True, help='Skip field validation (use only if already validated)')
def run_config(ignore_full, skip_validation):
    """Run registration using configuration from config.py file"""
    
    # Load configuration from file
    try:
        config = get_config_from_file()
    except Exception as e:
        print(f"❌ Error loading configuration from config.py: {e}")
        print("💡 Make sure config.py exists and is properly formatted.")
        return
    
    print("=== Taiwan Runner Registration (Using config.py) ===")
    print(f"Name: {config.name}")
    print(f"Email: {config.email}")
    print(f"Group Preference: {' -> '.join(config.group_preference)}")
    if config.start_time:
        print(f"Scheduled Start Time: {config.start_time}")
    print(f"Ignore Full Status: {ignore_full}")
    print(f"Skip Validation: {skip_validation}")
    print()
    
    # Wait until start time if specified
    if not config.wait_if_scheduled():
        print("❌ Failed to wait for start time")
        return
    
    # Run registration
    success = register_user_with_config(config, ignore_full, skip_validation)
    
    if success:
        print()
        print("🎉 Registration completed successfully!")
        print("Please check your email for confirmation.")
    else:
        print()
        print("❌ Registration failed. Please check the output above for details.")


@cli.command("validate-config")
def validate_config():
    """Validate configuration from config.py file"""
    
    # Load configuration from file
    try:
        config = get_config_from_file()
    except Exception as e:
        print(f"❌ Error loading configuration from config.py: {e}")
        print("💡 Make sure config.py exists and is properly formatted.")
        return
    
    print("=== Configuration Validation (from config.py) ===")
    print()
    print("📋 Current configuration:")
    print(f"  Name: {config.name}")
    print(f"  Sex: {config.sex}")
    print(f"  Birthday: {config.birthday}")
    print(f"  Certificate Type: {config.certificate_type}")
    print(f"  Certificate No: {config.certificate_no}")
    print(f"  Mobile: {config.mobile}")
    print(f"  Tel: {config.tel if config.tel else '(not provided)'}")
    print(f"  Address: {config.city} {config.district} {config.address}")
    print(f"  Email: {config.email}")
    print(f"  Emergency Contact: {config.emergency_contact} ({config.emergency_relationship}) - {config.emergency_tel}")
    print(f"  Group Preference: {' -> '.join(config.group_preference)}")
    if config.start_time:
        print(f"  Start Time: {config.start_time}")
    print()
    
    # Basic field validation
    print("🔍 Validating configuration fields...")
    field_issues = validate_config_fields(config)
    
    if field_issues:
        print("❌ Configuration field issues:")
        for issue in field_issues:
            print(f"  🚫 {issue}")
        print()
        print("📝 Please fix these issues in config.py and try again.")
        return
    
    print("✅ Configuration field validation passed")
    
    # API-level validation
    print("🔍 Performing API-level validation...")
    runner = TaiwanRunnerRegistration()
    
    # Convert config to registration dict (use dummy group_id for validation)
    registration_data = config.to_registration_dict("dummy-group-id")
    validation_errors = runner.validate_all_fields(registration_data)
    
    if not validation_errors:
        print("✅ All validations passed!")
        print()
        print("🎉 Your configuration is valid and ready for registration!")
        print("You can now use 'uv run python -m fast5k.main run-config' to start registration.")
    else:
        print(f"❌ Found {len(validation_errors)} API validation errors:")
        print()
        for field, error in validation_errors.items():
            print(f"  🚫 {field}: {error}")
        
        print()
        print("📝 Please fix the above errors in config.py and run validation again.")


@cli.command("config-help")
def config_help():
    """Show help for editing the configuration file"""
    print("=== Configuration File Help ===")
    print()
    print("📁 Configuration file location:")
    print("   fast5k/config.py")
    print()
    print("📝 How to customize your registration:")
    print("1. Open fast5k/config.py in your text editor")
    print("2. Edit the default values in the RegistrationConfig class")
    print("3. Save the file")
    print("4. Run validation: uv run python -m fast5k.main validate-config")
    print("5. Start registration: uv run python -m fast5k.main run-config")
    print()
    print("🔧 Key fields to customize:")
    print("  • name: Your full name (姓名)")
    print("  • certificate_no: Your ID number (身分證字號)")
    print("  • mobile: Your mobile phone (手機)")
    print("  • email: Your email address (電子郵件)")
    print("  • city, district, address: Your address (地址)")
    print("  • emergency_contact: Emergency contact name (緊急聯絡人)")
    print("  • emergency_tel: Emergency contact phone (緊急聯絡人電話)")
    print("  • group_preference: Preferred group order (組別偏好)")
    print("  • start_time: When to start registration (開始時間)")
    print()
    print("⏰ Start time examples:")
    print("  • start_time = '09:00:00'  # 9 AM today (or tomorrow if past)")
    print("  • start_time = '2025-12-25 09:00:00'  # Specific date and time")
    print("  • start_time = None  # Start immediately")
    print()
    print("🎯 Group preference examples:")
    print("  • group_preference = ['A', 'B', 'C', 'D', 'E']  # Try A first, then B, etc.")
    print("  • group_preference = ['C', 'D', 'E']  # Only try C, D, E groups")
    print()
    print("💡 Tips:")
    print("  • Use validate-config command to check your settings before registration")
    print("  • You can run 'python fast5k/config.py' to quickly check your config")
    print("  • Keep a backup of your working config.py file")


# Get default config for Click options
_default_config = RegistrationConfig()

@cli.command()
@click.option('--name', default=_default_config.name, help='Your name')
@click.option('--sex', default=_default_config.sex, type=click.Choice(['man', 'woman']), help='Gender')
@click.option('--birthday', default=_default_config.birthday, help='Birthday (YYYY-M-D format)')
@click.option('--certificate-type', default=_default_config.certificate_type, help='Certificate type')
@click.option('--certificate-no', default=_default_config.certificate_no, help='Certificate number')
@click.option('--mobile', default=_default_config.mobile, help='Mobile phone')
@click.option('--city', default=_default_config.city, help='City')
@click.option('--district', default=_default_config.district, help='District')
@click.option('--address', default=_default_config.address, help='Address')
@click.option('--email', default=_default_config.email, help='Email address')
@click.option('--emergency-contact', default=_default_config.emergency_contact, help='Emergency contact name')
@click.option('--emergency-tel', default=_default_config.emergency_tel, help='Emergency contact phone')
@click.option('--emergency-relationship', default=_default_config.emergency_relationship, help='Emergency contact relationship')
@click.option('--group-preference', default=",".join(_default_config.group_preference), help='Group preference order (comma-separated, e.g., C,D,E,B,A)')
@click.option('--start-time', help='Start registration at specific time (YYYY-MM-DD HH:MM:SS or HH:MM:SS)')
@click.option('--ignore-full', is_flag=True, help='Ignore full group status for testing')
@click.option('--skip-validation', is_flag=True, help='Skip field validation (use only if already validated)')
def run(name, sex, birthday, certificate_type, certificate_no, mobile, city, district, 
        address, email, emergency_contact, emergency_tel, emergency_relationship, 
        group_preference, start_time, ignore_full, skip_validation):
    """Run registration with specified parameters"""
    
    # Parse group preference
    group_pref_list = [g.strip().upper() for g in group_preference.split(',')]
    
    # Create configuration
    config = RegistrationConfig(
        name=name,
        sex=sex,
        birthday=birthday,
        certificate_type=certificate_type,
        certificate_no=certificate_no,
        mobile=mobile,
        city=city,
        district=district,
        address=address,
        email=email,
        emergency_contact=emergency_contact,
        emergency_tel=emergency_tel,
        emergency_relationship=emergency_relationship,
        group_preference=group_pref_list,
        start_time=start_time
    )
    
    print("=== Taiwan Runner Registration ===")
    print(f"Name: {config.name}")
    print(f"Group Preference: {' -> '.join(config.group_preference)}")
    if config.start_time:
        print(f"Scheduled Start Time: {config.start_time}")
    print(f"Ignore Full Status: {ignore_full}")
    print(f"Skip Validation: {skip_validation}")
    print()
    
    # Wait until start time if specified
    if not config.wait_if_scheduled():
        print("❌ Failed to wait for start time")
        return
    
    # Run registration
    success = register_user_with_config(config, ignore_full, skip_validation)
    
    if success:
        print()
        print("🎉 Registration completed successfully!")
        print("Please check your email for confirmation.")
    else:
        print()
        print("❌ Registration failed. Please check the output above for details.")


@cli.command()
@click.option('--start-time', required=True, help='Start registration at specific time (YYYY-MM-DD HH:MM:SS or HH:MM:SS)')
@click.option('--name', default=_default_config.name, help='Your name')
@click.option('--group-preference', default=",".join(_default_config.group_preference), help='Group preference order (comma-separated, e.g., C,D,E,B,A)')
@click.option('--ignore-full', is_flag=True, help='Ignore full group status for testing')
def schedule(start_time, name, group_preference, ignore_full):
    """Schedule registration to start at a specific time (uses default config for other fields)"""
    
    # Parse group preference
    group_pref_list = [g.strip().upper() for g in group_preference.split(',')]
    
    # Create configuration with defaults, allowing name and group preference override
    config = get_default_config()
    config.name = name
    config.group_preference = group_pref_list
    config.start_time = start_time
    
    print("=== Scheduled Taiwan Runner Registration ===")
    print(f"Name: {config.name}")
    print(f"Email: {config.email}")
    print(f"Group Preference: {' -> '.join(config.group_preference)}")
    print(f"Scheduled Start Time: {config.start_time}")
    print(f"Ignore Full Status: {ignore_full}")
    print()
    
    # Wait until start time
    if not config.wait_if_scheduled():
        print("❌ Failed to wait for start time")
        return
    
    # Run registration with validation (since this is a scheduled important registration)
    success = register_user_with_config(config, ignore_full, skip_validation=False)
    
    if success:
        print()
        print("🎉 Scheduled registration completed successfully!")
        print("Please check your email for confirmation.")
    else:
        print()
        print("❌ Scheduled registration failed. Please check the output above for details.")


@cli.command()
@click.option('--start-time', help='Start registration at specific time (YYYY-MM-DD HH:MM:SS or HH:MM:SS)')
@click.option('--ignore-full', is_flag=True, help='Ignore full group status for testing')
def test(start_time, ignore_full):
    """Test registration with default configuration"""
    
    config = get_default_config()
    config.start_time = start_time
    
    print("=== Taiwan Runner Registration Test ===")
    print(f"Using default config:")
    print(f"  Name: {config.name}")
    print(f"  Email: {config.email}")
    print(f"  Group Preference: {' -> '.join(config.group_preference)}")
    if config.start_time:
        print(f"  Scheduled Start Time: {config.start_time}")
    print(f"  Ignore Full Status: {ignore_full}")
    print()
    
    # Wait until start time if specified
    if not config.wait_if_scheduled():
        print("❌ Failed to wait for start time")
        return
    
    # Run registration
    success = register_user_with_config(config, ignore_full)
    
    if success:
        print()
        print("🎉 Test registration completed successfully!")
        print("Please check your email for confirmation.")
    else:
        print()
        print("❌ Test registration failed. Please check the output above for details.")


@cli.command()
@click.option('--name', default=_default_config.name, help='Your name')
@click.option('--sex', default=_default_config.sex, type=click.Choice(['man', 'woman']), help='Gender')
@click.option('--birthday', default=_default_config.birthday, help='Birthday (YYYY-M-D format)')
@click.option('--certificate-type', default=_default_config.certificate_type, help='Certificate type')
@click.option('--certificate-no', default=_default_config.certificate_no, help='Certificate number')
@click.option('--mobile', default=_default_config.mobile, help='Mobile phone')
@click.option('--city', default=_default_config.city, help='City')
@click.option('--district', default=_default_config.district, help='District')
@click.option('--address', default=_default_config.address, help='Address')
@click.option('--email', default=_default_config.email, help='Email address')
@click.option('--emergency-contact', default=_default_config.emergency_contact, help='Emergency contact name')
@click.option('--emergency-tel', default=_default_config.emergency_tel, help='Emergency contact phone')
@click.option('--emergency-relationship', default=_default_config.emergency_relationship, help='Emergency contact relationship')
@click.option('--tel', default=_default_config.tel, help='Landline phone (optional)')
def validate(name, sex, birthday, certificate_type, certificate_no, mobile, city, district, 
             address, email, emergency_contact, emergency_tel, emergency_relationship, tel):
    """Validate registration data without submitting"""
    
    # Create configuration
    config = RegistrationConfig(
        name=name,
        sex=sex,
        birthday=birthday,
        certificate_type=certificate_type,
        certificate_no=certificate_no,
        mobile=mobile,
        city=city,
        district=district,
        address=address,
        email=email,
        emergency_contact=emergency_contact,
        emergency_tel=emergency_tel,
        emergency_relationship=emergency_relationship,
        tel=tel
    )
    
    print("=== Taiwan Runner Registration Validation ===")
    print()
    print("📋 Configuration to validate:")
    print(f"  Name: {config.name}")
    print(f"  Sex: {config.sex}")
    print(f"  Birthday: {config.birthday}")
    print(f"  Certificate Type: {config.certificate_type}")
    print(f"  Certificate No: {config.certificate_no}")
    print(f"  Mobile: {config.mobile}")
    print(f"  Tel: {config.tel if config.tel else '(not provided)'}")
    print(f"  Address: {config.city} {config.district} {config.address}")
    print(f"  Email: {config.email}")
    print(f"  Emergency Contact: {config.emergency_contact} ({config.emergency_relationship}) - {config.emergency_tel}")
    print()
    
    # Create runner instance for validation
    runner = TaiwanRunnerRegistration()
    
    # Convert config to registration dict (use dummy group_id for validation)
    registration_data = config.to_registration_dict("dummy-group-id")
    
    # Perform validation
    print("🔍 Validating all fields...")
    validation_errors = runner.validate_all_fields(registration_data)
    
    if not validation_errors:
        print("✅ All validations passed!")
        print()
        print("🎉 Your configuration is valid and ready for registration!")
        print("You can now use the 'run' or 'test' commands to attempt registration.")
    else:
        print(f"❌ Found {len(validation_errors)} validation errors:")
        print()
        for field, error in validation_errors.items():
            print(f"  🚫 {field}: {error}")
        
        print()
        print("📝 Please fix the above errors and run validation again.")
        print("Use --help to see available options for each field.")


@cli.command()
def info():
    """Show current event and group information"""
    
    runner = TaiwanRunnerRegistration()
    
    print("=== Taiwan Runner Event Information ===")
    print()
    
    # Get active event
    print("🔍 Getting active event information...")
    active_info = runner.get_active_info()
    if not active_info:
        print("❌ No active event found")
        return
    
    # Get groups
    print("🔍 Getting available groups...")
    groups = runner.get_groups()
    if not groups:
        print("❌ No groups found")
        return
    
    print()
    print("📊 Group Status:")
    for i, group in enumerate(groups, 1):
        status = "🔴 FULL" if group["status"] == "Full" else "🟢 AVAILABLE"
        print(f"  {i}. {group['groupName']} - {status}")
        print(f"     Group ID: {group['groupId']}")
    
    print()
    print(f"📋 Total Groups: {len(groups)}")
    available_count = len([g for g in groups if g["status"] != "Full"])
    print(f"🟢 Available: {available_count}")
    print(f"🔴 Full: {len(groups) - available_count}")


@cli.command()
def examples():
    """Show usage examples for scheduled registration"""
    print("=== Taiwan Runner Registration Examples ===")
    print()
    print("🎯 Recommended workflow (using config.py):")
    print("1. Customize your settings:")
    print("   uv run python -m fast5k.main config-help")
    print("   # Edit fast5k/config.py with your information")
    print()
    print("2. Validate your configuration:")
    print("   uv run python -m fast5k.main validate-config")
    print()
    print("3. Run registration:")
    print("   uv run python -m fast5k.main run-config")
    print()
    print("� Configuration-based commands:")
    print("• uv run python -m fast5k.main run-config")
    print("  └─ Use settings from config.py (recommended)")
    print()
    print("• uv run python -m fast5k.main validate-config")
    print("  └─ Check your config.py settings")
    print()
    print("• uv run python -m fast5k.main config-help")
    print("  └─ Learn how to edit config.py")
    print()
    print("�🕐 Schedule registration for specific times:")
    print()
    print("1. Schedule for 9:00 AM today (or tomorrow if it's past 9 AM):")
    print("   uv run python -m fast5k.main schedule --start-time '09:00:00'")
    print()
    print("2. Schedule for 9:30 AM today:")
    print("   uv run python -m fast5k.main schedule --start-time '09:30'")
    print()
    print("3. Schedule for specific date and time:")
    print("   uv run python -m fast5k.main schedule --start-time '2025-12-25 10:00:00'")
    print()
    print("4. Schedule with custom name and group preference:")
    print("   uv run python -m fast5k.main schedule --start-time '09:00' --name '張小明' --group-preference 'A,B,C'")
    print()
    print("5. Regular registration with scheduled start time:")
    print("   uv run python -m fast5k.main run --start-time '09:00:00' --name '王大明'")
    print()
    print("6. Test registration at specific time:")
    print("   uv run python -m fast5k.main test --start-time '09:00:00'")
    print()
    print("📝 Time formats supported:")
    print("   - HH:MM:SS (e.g., '09:30:00')")
    print("   - HH:MM (e.g., '09:30')")
    print("   - YYYY-MM-DD HH:MM:SS (e.g., '2025-12-25 09:30:00')")
    print()
    print("⚠️  If the time has already passed today, it will schedule for tomorrow.")
    print("💡 Use config.py for the easiest setup - just edit once and reuse!")
    print("💡 Use 'schedule' command for quick setup with default config.")
    print("💡 Use 'run --start-time' for full customization of all parameters.")
    print()
    print("📊 Request Logging Commands:")
    print("• uv run python -m fast5k.main logs")
    print("  └─ View recent HTTP requests and responses")
    print()
    print("• uv run python -m fast5k.main logs-stats")
    print("  └─ Show request statistics and failure analysis")
    print()
    print("• uv run python -m fast5k.main logs-search --endpoint '%register%'")
    print("  └─ Search logs by endpoint pattern")
    print()
    print("• uv run python -m fast5k.main logs-clean --days 30")
    print("  └─ Clean logs older than 30 days")
    print()
    print("• uv run python -m fast5k.main logs-export --output requests.json")
    print("  └─ Export logs to JSON file")


@cli.command()
@click.option('--coverage', is_flag=True, help='Run tests with coverage report')
@click.option('--verbose', '-v', is_flag=True, help='Run tests with verbose output')
def tests(coverage, verbose):
    """Run the test suite using pytest"""
    import subprocess
    import sys
    
    cmd = ["uv", "run", "pytest", "tests/"]
    
    if verbose:
        cmd.append("-v")
    else:
        cmd.append("-q")
    
    if coverage:
        cmd.extend(["--cov=fast5k", "--cov-report=term-missing"])
    
    print("🧪 Running test suite...")
    print(f"Command: {' '.join(cmd)}")
    print()
    
    try:
        result = subprocess.run(cmd, cwd=".", check=False)
        if result.returncode == 0:
            print()
            print("✅ All tests passed!")
        else:
            print()
            print("❌ Some tests failed. See output above for details.")
        sys.exit(result.returncode)
    except FileNotFoundError:
        print("❌ Error: uv not found. Please install uv or run tests manually:")
        print("  pytest tests/")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        sys.exit(1)


@cli.command()
@click.option('--limit', default=10, help='Number of recent requests to show')
def logs(limit):
    """View recent request logs"""
    logger = RequestLogger()
    
    print(f"=== Recent {limit} Requests ===")
    print()
    
    try:
        requests = logger.get_recent_requests(limit)
        
        if not requests:
            print("📭 No requests found in the log database.")
            print(f"💾 Database location: {logger.db_path}")
            return
        
        for req in requests:
            timestamp = req['timestamp'][:19]  # Remove microseconds for readability
            duration = f"({req['duration_ms']}ms)" if req['duration_ms'] else ""
            success_icon = "✅" if req['success'] else "❌"
            
            print(f"{success_icon} [{timestamp}] {req['method']} {req['url']}")
            if req['status_code']:
                print(f"   → Status: {req['status_code']} {duration}")
            
            # Show payload for POST requests (truncated)
            if req['method'] == 'POST' and req['payload']:
                payload_preview = req['payload'][:100]
                if len(req['payload']) > 100:
                    payload_preview += "..."
                print(f"   → Payload: {payload_preview}")
            
            # Show error message if failed
            if req['error_message']:
                print(f"   → Error: {req['error_message']}")
            
            print()
        
        # Show statistics
        stats = logger.get_stats()
        print(f"📊 Statistics:")
        print(f"   Total requests: {stats['total_requests']}")
        print(f"   Success rate: {stats['success_rate']}%")
        if stats['average_duration_ms']:
            print(f"   Average duration: {stats['average_duration_ms']}ms")
            
    except Exception as e:
        print(f"❌ Error reading logs: {e}")


@cli.command("logs-stats")
def logs_stats():
    """Show request log statistics"""
    logger = RequestLogger()
    
    print("=== Request Log Statistics ===")
    print()
    
    try:
        stats = logger.get_stats()
        
        print(f"📊 Overall Statistics:")
        print(f"   Total requests: {stats['total_requests']}")
        print(f"   Successful requests: {stats['successful_requests']}")
        print(f"   Failed requests: {stats['failed_requests']}")
        print(f"   Success rate: {stats['success_rate']}%")
        
        if stats['average_duration_ms']:
            print(f"   Average response time: {stats['average_duration_ms']}ms")
        
        print()
        print(f"🔝 Top API Endpoints:")
        for endpoint in stats['top_endpoints']:
            print(f"   {endpoint['count']}x - {endpoint['url']}")
        
        print()
        print(f"💾 Database location: {logger.db_path}")
        
        # Show failed requests if any
        failed_requests = logger.get_failed_requests(5)
        if failed_requests:
            print()
            print(f"❌ Recent Failed Requests:")
            for req in failed_requests:
                timestamp = req['timestamp'][:19]
                print(f"   [{timestamp}] {req['method']} {req['url']} -> {req['status_code']}")
                if req['error_message']:
                    print(f"      Error: {req['error_message']}")
                    
    except Exception as e:
        print(f"❌ Error reading log statistics: {e}")


@cli.command("logs-search")
@click.option('--endpoint', help='Filter by endpoint pattern (e.g., "%register%")')
@click.option('--limit', default=20, help='Number of requests to show')
def logs_search(endpoint, limit):
    """Search request logs by endpoint"""
    logger = RequestLogger()
    
    if not endpoint:
        print("❌ Please specify an endpoint pattern to search for.")
        print("💡 Example: uv run python -m fast5k.main logs-search --endpoint '%register%'")
        return
    
    print(f"=== Searching for requests matching: {endpoint} ===")
    print()
    
    try:
        requests = logger.get_requests_by_url(endpoint, limit)
        
        if not requests:
            print(f"📭 No requests found matching pattern: {endpoint}")
            return
        
        for req in requests:
            timestamp = req['timestamp'][:19]
            duration = f"({req['duration_ms']}ms)" if req['duration_ms'] else ""
            success_icon = "✅" if req['success'] else "❌"
            
            print(f"{success_icon} [{timestamp}] {req['method']} {req['url']}")
            if req['status_code']:
                print(f"   → Status: {req['status_code']} {duration}")
            
            # Show response data preview for successful requests
            if req['success'] and req['response_data']:
                try:
                    response_preview = req['response_data'][:200]
                    if len(req['response_data']) > 200:
                        response_preview += "..."
                    print(f"   → Response: {response_preview}")
                except Exception:
                    pass
            
            print()
            
    except Exception as e:
        print(f"❌ Error searching logs: {e}")


@cli.command("logs-clean")
@click.option('--days', default=30, help='Number of days to keep (older entries will be deleted)')
def logs_clean(days):
    """Clean old log entries"""
    logger = RequestLogger()
    
    print(f"=== Cleaning logs older than {days} days ===")
    print()
    
    try:
        deleted_count = logger.clear_old_logs(days)
        
        if deleted_count > 0:
            print(f"🗑️  Deleted {deleted_count} old log entries")
        else:
            print("✨ No old entries found to delete")
        
        # Show current stats after cleanup
        stats = logger.get_stats()
        print(f"📊 Remaining entries: {stats['total_requests']}")
        
    except Exception as e:
        print(f"❌ Error cleaning logs: {e}")


@cli.command("logs-export")
@click.option('--output', required=True, help='Output JSON file path')
@click.option('--limit', help='Number of recent requests to export (all if not specified)')
def logs_export(output, limit):
    """Export request logs to JSON file"""
    logger = RequestLogger()
    
    limit_int = int(limit) if limit else None
    limit_text = f"recent {limit}" if limit else "all"
    
    print(f"=== Exporting {limit_text} logs to {output} ===")
    print()
    
    try:
        exported_count = logger.export_logs(output, limit_int)
        
        print(f"✅ Exported {exported_count} requests to {output}")
        
        # Show file size
        import os
        file_size = os.path.getsize(output)
        if file_size < 1024:
            print(f"📁 File size: {file_size} bytes")
        elif file_size < 1024 * 1024:
            print(f"📁 File size: {file_size / 1024:.1f} KB")
        else:
            print(f"📁 File size: {file_size / (1024 * 1024):.1f} MB")
            
    except Exception as e:
        print(f"❌ Error exporting logs: {e}")


@cli.command("gradio")
@click.option('--host', default='127.0.0.1', help='Host to bind the server to')
@click.option('--port', default=7860, help='Port to bind the server to')
@click.option('--share', is_flag=True, help='Create a public link')
@click.option('--debug', is_flag=True, help='Enable debug mode')
def gradio_server(host, port, share, debug):
    """Launch Gradio web server for config management and registration monitoring"""
    try:
        from .gradio_server import create_gradio_app
        
        click.echo(f"Starting Gradio server on {host}:{port}")
        if share:
            click.echo("Creating public link...")
        
        app = create_gradio_app()
        app.launch(
            server_name=host,
            server_port=port,
            share=share,
            debug=debug,
            show_error=True
        )
    except ImportError:
        click.echo("Gradio not installed. Run: uv add gradio", err=True)
    except Exception as e:
        click.echo(f"Error starting Gradio server: {e}", err=True)


if __name__ == "__main__":
    cli()
