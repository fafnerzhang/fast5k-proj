"""
Test registration configuration structure and functionality
"""

import pytest
from fast5k.main import RegistrationConfig, get_default_config


class TestRegistrationConfig:
    """Test class for RegistrationConfig dataclass structure and methods"""
    
    def test_default_config_has_all_required_fields(self):
        """Test that default configuration has all required fields"""
        config = RegistrationConfig()
        
        # Check that all required fields exist and have some value
        required_fields = [
            "name", "sex", "birthday", "certificate_type", "certificate_no",
            "mobile", "city", "district", "address", "email", "sport_type",
            "channel", "emergency_contact", "emergency_tel", 
            "emergency_relationship", "tel", "country", "group_preference"
        ]
        
        for field in required_fields:
            assert hasattr(config, field), f"Missing required field: {field}"
            # Don't test specific values, just ensure they exist
            value = getattr(config, field)
            if field == "group_preference":
                assert isinstance(value, list), f"Field '{field}' should be a list"
                assert len(value) > 0, f"Field '{field}' should not be empty"
            elif field == "tel":  # Optional field can be empty
                assert isinstance(value, str), f"Field '{field}' should be string"
            else:
                assert value is not None, f"Field '{field}' should not be None"
                assert isinstance(value, str), f"Field '{field}' should be string"
                assert value.strip() != "", f"Field '{field}' should not be empty"
    
    def test_custom_config_creation(self):
        """Test creation of custom configuration"""
        config = RegistrationConfig(
            name="測試用戶",
            sex="woman",
            birthday="1990-6-15",
            email="custom@test.com",
            group_preference=["A", "B", "C"]
        )
        
        # Check custom values
        assert config.name == "測試用戶"
        assert config.sex == "woman"
        assert config.birthday == "1990-6-15"
        assert config.email == "custom@test.com"
        assert config.group_preference == ["A", "B", "C"]
        
        # Check that other fields still exist (don't test specific values)
        assert hasattr(config, "certificate_type")
        assert hasattr(config, "mobile")
        assert config.certificate_type is not None
        assert config.mobile is not None
    
    def test_to_registration_dict_structure(self):
        """Test conversion to registration dictionary has correct structure"""
        config = RegistrationConfig(
            name="測試用戶",
            email="test@example.com"
        )
        
        group_id = "test-group-123"
        reg_dict = config.to_registration_dict(group_id)
        
        # Check that all required fields are present
        required_fields = [
            "name", "sex", "birthday", "certificate_type", "certificate_no",
            "mobile", "city", "district", "address", "email", "sport_type",
            "channel", "emergency_contact", "emergency_tel", "emergency_relationship",
            "tel", "country", "group_id"
        ]
        
        for field in required_fields:
            assert field in reg_dict, f"Field '{field}' should be in registration dict"
        
        # Check specific values that were set
        assert reg_dict["name"] == "測試用戶"
        assert reg_dict["email"] == "test@example.com"
        assert reg_dict["group_id"] == "test-group-123"
    
    def test_get_default_config_function(self):
        """Test the get_default_config function returns proper instance"""
        config = get_default_config()
        
        assert isinstance(config, RegistrationConfig)
        assert hasattr(config, "name")
        assert hasattr(config, "sex")
        assert hasattr(config, "group_preference")
        assert isinstance(config.group_preference, list)
        assert len(config.group_preference) > 0
    
    def test_config_immutability_after_dict_conversion(self):
        """Test that original config is not modified when creating dict"""
        config = RegistrationConfig(name="原始名稱")
        original_name = config.name
        
        # Create registration dict with different group_id
        reg_dict1 = config.to_registration_dict("group1")
        reg_dict2 = config.to_registration_dict("group2")
        
        # Original config should be unchanged
        assert config.name == original_name
        
        # Dicts should have different group_ids but same other data
        assert reg_dict1["group_id"] == "group1"
        assert reg_dict2["group_id"] == "group2"
        assert reg_dict1["name"] == reg_dict2["name"] == "原始名稱"
    
    def test_config_with_empty_optional_fields(self):
        """Test config with empty optional fields"""
        config = RegistrationConfig(
            tel="",  # Optional field
            sport_type="",
            channel=""
        )
        
        reg_dict = config.to_registration_dict("test-group")
        
        # Optional fields should be present but can be empty
        assert "tel" in reg_dict
        assert "sport_type" in reg_dict
        assert "channel" in reg_dict
        
        # Values should match what was set
        assert reg_dict["tel"] == ""
        assert reg_dict["sport_type"] == ""
        assert reg_dict["channel"] == ""
    
    def test_group_preference_list_handling(self):
        """Test group preference list handling"""
        # Test with different preference orders
        preferences = [
            ["A", "B", "C", "D", "E"],
            ["E", "D", "C", "B", "A"],
            ["C"],  # Single preference
            ["B", "D"],  # Partial preferences
        ]
        
        for pref_list in preferences:
            config = RegistrationConfig(group_preference=pref_list)
            assert config.group_preference == pref_list
            assert isinstance(config.group_preference, list)
    
    def test_config_field_types(self):
        """Test that config fields have correct types"""
        config = RegistrationConfig()
        
        # String fields
        string_fields = [
            "name", "sex", "birthday", "certificate_type", "certificate_no",
            "mobile", "city", "district", "address", "email", "sport_type",
            "channel", "emergency_contact", "emergency_tel", 
            "emergency_relationship", "tel", "country"
        ]
        
        for field in string_fields:
            value = getattr(config, field)
            assert isinstance(value, str), f"Field '{field}' should be string, got {type(value)}"
        
        # List field
        assert isinstance(config.group_preference, list)
        assert all(isinstance(item, str) for item in config.group_preference)
    
    def test_config_equality(self):
        """Test config equality comparison"""
        config1 = RegistrationConfig(name="測試")
        config2 = RegistrationConfig(name="測試")
        config3 = RegistrationConfig(name="不同")
        
        # Same configs should be equal
        assert config1 == config2
        
        # Different configs should not be equal
        assert config1 != config3
    
    def test_config_repr_contains_class_name(self):
        """Test config string representation contains class name"""
        config = RegistrationConfig(name="測試用戶")
        repr_str = repr(config)
        
        # Should contain class name
        assert "RegistrationConfig" in repr_str
        # Should contain the custom name
        assert "測試用戶" in repr_str
    
    def test_config_accepts_all_field_overrides(self):
        """Test that config accepts overrides for all fields"""
        custom_values = {
            "name": "自訂名稱",
            "sex": "woman",
            "birthday": "1995-1-1",
            "certificate_type": "other",
            "certificate_no": "CUSTOM123",
            "mobile": "0987654321",
            "city": "自訂城市",
            "district": "自訂區域",
            "address": "自訂地址",
            "email": "custom@example.com",
            "sport_type": "running",
            "channel": "facebook",
            "emergency_contact": "緊急聯絡人",
            "emergency_tel": "0912345678",
            "emergency_relationship": "朋友",
            "tel": "0223456789",
            "country": "taiwan",
            "group_preference": ["A", "B"]
        }
        
        config = RegistrationConfig(**custom_values)
        
        # Verify all custom values were set
        for field, expected_value in custom_values.items():
            actual_value = getattr(config, field)
            assert actual_value == expected_value, f"Field '{field}' not set correctly"
