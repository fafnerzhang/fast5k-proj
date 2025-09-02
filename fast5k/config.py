#!/usr/bin/env python3
"""
Taiwan Runner Registration Configuration

Edit this file to customize your registration settings.
All fields are explained with examples below.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class RegistrationConfig:
    """Registration configuration data class"""
    
    # Personal Information
    name: str = "王志堅"  # Your full name (姓名)
    sex: str = "man"  # Gender: "man" or "woman" (性別)
    birthday: str = "1994-5-15"  # Birthday in YYYY-M-D format (生日)
    
    # Identity/Certificate Information
    certificate_type: str = "identity"  # Certificate type: "identity" or other (證件類型)
    certificate_no: str = "A109728019"  # ID number or certificate number (身分證字號)
    
    # Contact Information
    mobile: str = "0912345678"  # Mobile phone number (手機號碼)
    email: str = "test@example.com"  # Email address (電子郵件)
    tel: str = ""  # Landline phone (optional) (市話，可留空)
    
    # Address Information
    city: str = "新北市"  # City (城市)
    district: str = "板橋區"  # District (區域)
    address: str = "中山路一段88號"  # Detailed address (詳細地址)
    country: str = "none"  # Country (usually "none" for Taiwan events)
    
    # Additional Information
    sport_type: str = "other"  # Sport type preference
    channel: str = "other"  # How you heard about the event
    
    # Emergency Contact
    emergency_contact: str = "林春嬌"  # Emergency contact name (緊急聯絡人)
    emergency_tel: str = "0987654321"  # Emergency contact phone (緊急聯絡人電話)
    emergency_relationship: str = "配偶"  # Relationship to emergency contact (關係)
    
    # Registration Preferences
    group_preference: List[str] = field(default_factory=lambda: ["C", "D", "E", "B", "A"])
    # Group preference order. Common groups: A, B, C, D, E
    # The system will try to register for groups in this order
    # 組別偏好順序，系統會按此順序嘗試報名
    
    # Scheduling (Optional)
    start_time: Optional[str] = None
    # Start time for scheduled registration (預約開始時間)
    # Formats: "YYYY-MM-DD HH:MM:SS" or "HH:MM:SS" or "HH:MM"
    # Example: "2025-01-15 09:00:00" or "09:00:00" or "09:00"
    # Leave as None if you want to start immediately
    
    def to_registration_dict(self, group_id: str) -> dict:
        """Convert config to registration data dictionary"""
        return {
            "name": self.name,
            "sex": self.sex,
            "birthday": self.birthday,
            "certificate_type": self.certificate_type,
            "certificate_no": self.certificate_no,
            "mobile": self.mobile,
            "city": self.city,
            "district": self.district,
            "address": self.address,
            "email": self.email,
            "sport_type": self.sport_type,
            "channel": self.channel,
            "emergency_contact": self.emergency_contact,
            "emergency_tel": self.emergency_tel,
            "emergency_relationship": self.emergency_relationship,
            "tel": self.tel,
            "country": self.country,
            "group_id": group_id
        }
    
    def wait_if_scheduled(self) -> bool:
        """Wait until start time if specified"""
        if self.start_time:
            # Import here to avoid circular import
            try:
                from .main import wait_until_time
            except ImportError:
                from main import wait_until_time
            return wait_until_time(self.start_time)
        return True  # No waiting needed if start_time is not set


def get_user_config() -> RegistrationConfig:
    """
    Get user configuration from this file
    
    Users should edit the default values in the RegistrationConfig class above
    to customize their registration settings.
    """
    return RegistrationConfig()


# Example configurations for different scenarios
class ExampleConfigs:
    """Example configurations for reference"""
    
    @staticmethod
    def quick_morning_registration() -> RegistrationConfig:
        """Example: Quick registration at 9 AM with default settings"""
        config = RegistrationConfig()
        config.start_time = "09:00:00"
        config.group_preference = ["A", "B", "C", "D", "E"]  # Try premium groups first
        return config
    
    @staticmethod
    def custom_user_example() -> RegistrationConfig:
        """Example: Custom user configuration"""
        return RegistrationConfig(
            name="張小明",
            sex="man",
            birthday="1990-6-20",
            certificate_no="B123456789",
            mobile="0923456789",
            email="zhang.xiaoming@example.com",
            city="台北市",
            district="信義區",
            address="信義路五段7號",
            emergency_contact="張大華",
            emergency_tel="0934567890",
            emergency_relationship="父親",
            group_preference=["B", "C", "A", "D", "E"],
            start_time="08:30:00"
        )


# Configuration validation helpers
def validate_config_fields(config: RegistrationConfig) -> List[str]:
    """
    Validate configuration fields and return list of issues
    
    Returns:
        List of validation error messages, empty if all valid
    """
    issues = []
    
    # Check required fields
    if not config.name.strip():
        issues.append("Name cannot be empty")
    
    if not config.certificate_no.strip():
        issues.append("Certificate number cannot be empty")
    
    if not config.mobile.strip():
        issues.append("Mobile phone cannot be empty")
    
    if not config.email.strip():
        issues.append("Email cannot be empty")
    elif "@" not in config.email:
        issues.append("Email must contain @ symbol")
    
    if not config.emergency_contact.strip():
        issues.append("Emergency contact name cannot be empty")
    
    if not config.emergency_tel.strip():
        issues.append("Emergency contact phone cannot be empty")
    
    # Check format of birthday
    try:
        parts = config.birthday.split("-")
        if len(parts) != 3:
            raise ValueError
        year, month, day = map(int, parts)
        if year < 1900 or year > 2100:
            issues.append("Birthday year seems invalid")
        if month < 1 or month > 12:
            issues.append("Birthday month must be 1-12")
        if day < 1 or day > 31:
            issues.append("Birthday day must be 1-31")
    except ValueError:
        issues.append("Birthday must be in YYYY-M-D format (e.g., 1994-5-15)")
    
    # Check group preference
    if not config.group_preference:
        issues.append("Group preference cannot be empty")
    
    # Check sex value
    if config.sex not in ["man", "woman"]:
        issues.append("Sex must be 'man' or 'woman'")
    
    return issues


if __name__ == "__main__":
    # Quick validation test when running this file directly
    print("=== Configuration Validation ===")
    config = get_user_config()
    
    print(f"Name: {config.name}")
    print(f"Email: {config.email}")
    print(f"Group Preference: {' -> '.join(config.group_preference)}")
    if config.start_time:
        print(f"Start Time: {config.start_time}")
    
    issues = validate_config_fields(config)
    if issues:
        print("\n❌ Configuration Issues Found:")
        for issue in issues:
            print(f"  🚫 {issue}")
        print("\n📝 Please fix these issues in config.py")
    else:
        print("\n✅ Configuration looks good!")
        print("You can now use 'uv run python -m fast5k.main run-config' to start registration")
