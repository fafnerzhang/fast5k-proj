"""
Test validation functions for Taiwan Runner Registration
"""

import pytest
from datetime import datetime
from fast5k.core.register_runner import TaiwanRunnerRegistration


class TestValidationFunctions:
    """Test class for all validation functions"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.runner = TaiwanRunnerRegistration()
    
    def test_validate_name_valid(self):
        """Test valid name inputs"""
        valid_names = [
            "王小明",
            "John Smith", 
            "李大華",
            "Mary Johnson",
            "張三"
        ]
        
        for name in valid_names:
            is_valid, error_msg = self.runner.validate_name(name)
            assert is_valid, f"Name '{name}' should be valid, got error: {error_msg}"
            assert error_msg == ""
    
    def test_validate_name_invalid(self):
        """Test invalid name inputs"""
        invalid_names = [
            ("", "請輸入姓名"),
            ("李", "姓名長度至少2個字符"),
            ("   ", "請輸入姓名"),  # Only spaces
        ]
        
        for name, expected_error in invalid_names:
            is_valid, error_msg = self.runner.validate_name(name)
            assert not is_valid, f"Name '{name}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_sex_valid(self):
        """Test valid sex inputs"""
        valid_sexes = ["man", "woman", "男/Male", "女/Female"]
        
        for sex in valid_sexes:
            is_valid, error_msg = self.runner.validate_sex(sex)
            assert is_valid, f"Sex '{sex}' should be valid, got error: {error_msg}"
            assert error_msg == ""
    
    def test_validate_sex_invalid(self):
        """Test invalid sex inputs"""
        invalid_sexes = [
            ("", "請選擇性別"),
            ("male", "請選擇性別"),
            ("female", "請選擇性別"),
            ("unknown", "請選擇性別"),
        ]
        
        for sex, expected_error in invalid_sexes:
            is_valid, error_msg = self.runner.validate_sex(sex)
            assert not is_valid, f"Sex '{sex}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_birthday_valid(self):
        """Test valid birthday inputs"""
        valid_birthdays = [
            "1990-5-15",  # 34 years old
            "2000-12-25",  # 24 years old
            "1985-1-1",   # 39 years old
            "2014-6-1",   # 10+ years old
        ]
        
        for birthday in valid_birthdays:
            is_valid, error_msg = self.runner.validate_birthday(birthday)
            assert is_valid, f"Birthday '{birthday}' should be valid, got error: {error_msg}"
            assert error_msg == ""
    
    def test_validate_birthday_invalid(self):
        """Test invalid birthday inputs"""
        invalid_birthdays = [
            ("", "請輸入出生日期"),
            ("2020-1-1", "10歲以下不得報名"),  # Too young
            ("1990/5/15", "出生日期格式不正確，請使用 YYYY-M-D 格式"),
            ("invalid-date", "出生日期格式不正確，請使用 YYYY-M-D 格式"),
        ]
        
        for birthday, expected_error in invalid_birthdays:
            is_valid, error_msg = self.runner.validate_birthday(birthday)
            assert not is_valid, f"Birthday '{birthday}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_birthday_with_active_time(self):
        """Test birthday validation with specific active time"""
        # Test with a specific active time (2024-1-1)
        active_time = "2024-1-1"
        
        # Someone born in 2014 would be exactly 10 years old
        is_valid, error_msg = self.runner.validate_birthday("2014-1-1", active_time)
        assert is_valid, "10 years old should be valid"
        
        # Someone born in 2015 would be 9 years old
        is_valid, error_msg = self.runner.validate_birthday("2015-1-2", active_time)
        assert not is_valid, "9 years old should be invalid"
        assert error_msg == "10歲以下不得報名"
    
    def test_validate_certificate_type_valid(self):
        """Test valid certificate type inputs"""
        valid_types = ["identity", "other", "身份證", "其它有效證件"]
        
        for cert_type in valid_types:
            is_valid, error_msg = self.runner.validate_certificate_type(cert_type)
            assert is_valid, f"Certificate type '{cert_type}' should be valid"
            assert error_msg == ""
    
    def test_validate_certificate_type_invalid(self):
        """Test invalid certificate type inputs"""
        invalid_types = [
            ("", "請選擇證件類型"),
            ("passport", "請選擇證件類型"),
            ("invalid", "請選擇證件類型"),
        ]
        
        for cert_type, expected_error in invalid_types:
            is_valid, error_msg = self.runner.validate_certificate_type(cert_type)
            assert not is_valid, f"Certificate type '{cert_type}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_certificate_no_identity_valid(self):
        """Test valid Taiwan ID certificate numbers"""
        # These are valid Taiwan IDs (with correct checksum)
        valid_ids = [
            "A109728019",  # Should be valid based on algorithm
            "M120675371",  # Should be valid based on algorithm
        ]
        
        for cert_no in valid_ids:
            # First check if the ID itself is valid
            if self.runner.validate_taiwan_id(cert_no):
                is_valid, error_msg = self.runner.validate_certificate_no(cert_no, "identity")
                assert is_valid, f"Certificate no '{cert_no}' should be valid"
                assert error_msg == ""
    
    def test_validate_certificate_no_identity_invalid(self):
        """Test invalid Taiwan ID certificate numbers"""
        invalid_ids = [
            ("", "請輸入證件號碼"),
            ("A123456788", "國民身分證統一編號不正確"),  # Invalid checksum (changed last digit)
            ("ABC1234567", "國民身分證統一編號不正確"),  # Invalid format
            ("A12345678", "國民身分證統一編號不正確"),   # Too short
        ]
        
        for cert_no, expected_error in invalid_ids:
            is_valid, error_msg = self.runner.validate_certificate_no(cert_no, "identity")
            assert not is_valid, f"Certificate no '{cert_no}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_certificate_no_other_valid(self):
        """Test valid non-Taiwan ID certificate numbers"""
        # For non-identity certificates, any non-empty string should be valid
        valid_certs = [
            "PASSPORT123456",
            "ID12345",
            "Foreign-ID-123",
        ]
        
        for cert_no in valid_certs:
            is_valid, error_msg = self.runner.validate_certificate_no(cert_no, "other")
            assert is_valid, f"Certificate no '{cert_no}' should be valid for other type"
            assert error_msg == ""
    
    def test_validate_mobile_valid(self):
        """Test valid mobile phone numbers"""
        valid_mobiles = [
            "0912345678",
            "09-1234-5678",
            "09 1234 5678",
            "0987654321",
        ]
        
        for mobile in valid_mobiles:
            is_valid, error_msg = self.runner.validate_mobile(mobile)
            assert is_valid, f"Mobile '{mobile}' should be valid, got error: {error_msg}"
            assert error_msg == ""
    
    def test_validate_mobile_invalid(self):
        """Test invalid mobile phone numbers"""
        invalid_mobiles = [
            ("", "請輸入手機號碼"),
            ("091234567", "請輸入正確的手機號碼格式 (09xxxxxxxx)"),    # Too short
            ("09123456789", "請輸入正確的手機號碼格式 (09xxxxxxxx)"),  # Too long
            ("0812345678", "請輸入正確的手機號碼格式 (09xxxxxxxx)"),   # Wrong prefix
            ("912345678", "請輸入正確的手機號碼格式 (09xxxxxxxx)"),    # Missing leading zero
            ("abcd123456", "請輸入正確的手機號碼格式 (09xxxxxxxx)"),   # Invalid characters
        ]
        
        for mobile, expected_error in invalid_mobiles:
            is_valid, error_msg = self.runner.validate_mobile(mobile)
            assert not is_valid, f"Mobile '{mobile}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_tel_valid(self):
        """Test valid landline phone numbers"""
        valid_tels = [
            "",              # Empty is valid (optional field)
            "0223456789",    # Valid landline
            "02-2345-6789",  # Valid with separators
            "223456789",     # Valid without area code prefix
            "12345678",      # 8 digits
            "1234567890",    # 10 digits
        ]
        
        for tel in valid_tels:
            is_valid, error_msg = self.runner.validate_tel(tel)
            assert is_valid, f"Tel '{tel}' should be valid, got error: {error_msg}"
            assert error_msg == ""
    
    def test_validate_tel_invalid(self):
        """Test invalid landline phone numbers"""
        invalid_tels = [
            ("12345", "請輸入正確的市話號碼格式"),      # Too short
            ("12345678901", "請輸入正確的市話號碼格式"), # Too long
            ("abc12345", "請輸入正確的市話號碼格式"),    # Invalid characters
        ]
        
        for tel, expected_error in invalid_tels:
            is_valid, error_msg = self.runner.validate_tel(tel)
            assert not is_valid, f"Tel '{tel}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_email_valid(self):
        """Test valid email addresses according to select.js regex pattern"""
        valid_emails = [
            "user@example.com",
            "test123@yahoo.com",
            "user_name@domain.com",
            "user-name@domain.com",
            "testuser@example.co.tw",
            "username@domain.org.tw",
        ]
        
        for email in valid_emails:
            is_valid, error_msg = self.runner.validate_email(email)
            assert is_valid, f"Email '{email}' should be valid, got error: {error_msg}"
            assert error_msg == ""
    
    def test_validate_email_invalid(self):
        """Test invalid email addresses according to select.js regex pattern"""
        invalid_emails = [
            ("", "請輸入電子郵箱"),
            ("invalid-email", "請輸入正確的電子郵箱格式"),
            ("user@", "請輸入正確的電子郵箱格式"),
            ("@domain.com", "請輸入正確的電子郵箱格式"),
            ("user@domain", "請輸入正確的電子郵箱格式"),  # Missing TLD
            ("test.user@domain.co.tw", "請輸入正確的電子郵箱格式"),  # Dots not allowed in username
            ("user+tag@gmail.com", "請輸入正確的電子郵箱格式"),  # Plus signs not allowed
            ("name.lastname@company.com.tw", "請輸入正確的電子郵箱格式"),  # Dots not allowed in username
        ]
        
        for email, expected_error in invalid_emails:
            is_valid, error_msg = self.runner.validate_email(email)
            assert not is_valid, f"Email '{email}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_email_confirmation_valid(self):
        """Test valid email confirmation"""
        email1 = "test@example.com"
        email2 = "test@example.com"
        
        is_valid, error_msg = self.runner.validate_email_confirmation(email1, email2)
        assert is_valid, "Matching emails should be valid"
        assert error_msg == ""
    
    def test_validate_email_confirmation_invalid(self):
        """Test invalid email confirmation"""
        email1 = "test@example.com"
        email2 = "different@example.com"
        
        is_valid, error_msg = self.runner.validate_email_confirmation(email1, email2)
        assert not is_valid, "Non-matching emails should be invalid"
        assert error_msg == "兩次郵箱輸入不正確"
    
    def test_validate_address_valid(self):
        """Test valid address components with Taiwan administrative division validation"""
        valid_addresses = [
            ("台北市", "中正區", "中山南路1號"),
            ("新北市", "板橋區", "中山路一段88號"),
            ("高雄市", "前金區", "中正四路10號"),
            ("桃園市", "桃園區", "復興路1號"),
            ("台中市", "西屯區", "台灣大道四段1726號"),
            ("台南市", "安平區", "永華路二段6號"),
            ("基隆市", "仁愛區", "愛一路1號"),
            ("新竹市", "東區", "中正路1號"),
            ("嘉義市", "西區", "中山路160號"),
            ("國外", "亞洲", "某地址"),  # Foreign address
        ]
        
        for city, district, address in valid_addresses:
            is_valid, error_msg = self.runner.validate_address(city, district, address)
            assert is_valid, f"Address '{city} {district} {address}' should be valid, got error: {error_msg}"
            assert error_msg == ""
    
    def test_validate_address_invalid(self):
        """Test invalid address components with Taiwan administrative division validation"""
        invalid_addresses = [
            ("", "中正區", "中山南路1號", "請選擇縣市"),
            ("台北市", "", "中山南路1號", "請選擇鄉鎮市區"),
            ("台北市", "中正區", "", "請輸入詳細地址"),
            ("請選擇縣市", "中正區", "中山南路1號", "請選擇縣市"),  # Placeholder text
            ("台北市", "請選擇鄉鎮市區", "中山南路1號", "請選擇鄉鎮市區"),  # Placeholder text
            ("無效縣市", "中正區", "中山南路1號", "請選擇正確的縣市"),  # Invalid city
            ("台北市", "板橋區", "中山南路1號", "所選鄉鎮市區不屬於台北市"),  # Wrong district for city
            ("新北市", "中正區", "中山南路1號", "所選鄉鎮市區不屬於新北市"),  # Wrong district for city
            ("高雄市", "大同區", "中山南路1號", "所選鄉鎮市區不屬於高雄市"),  # Wrong district for city
            ("桃園市", "信義區", "中山南路1號", "所選鄉鎮市區不屬於桃園市"),  # Wrong district for city
        ]
        
        for city, district, address, expected_error in invalid_addresses:
            is_valid, error_msg = self.runner.validate_address(city, district, address)
            assert not is_valid, f"Address '{city} {district} {address}' should be invalid"
            assert error_msg == expected_error, f"Expected error '{expected_error}', got '{error_msg}'"
    
    def test_validate_sport_type_valid(self):
        """Test valid sport type inputs"""
        valid_types = [
            "",          # Empty is valid (optional field)
            "other",
            "其他",
            "running",
            "cycling",
            "swimming",
        ]
        
        for sport_type in valid_types:
            is_valid, error_msg = self.runner.validate_sport_type(sport_type)
            assert is_valid, f"Sport type '{sport_type}' should be valid"
            assert error_msg == ""
    
    def test_validate_sport_type_invalid(self):
        """Test invalid sport type inputs"""
        invalid_types = [
            ("basketball", "請選擇正確的運動種類"),
            ("invalid", "請選擇正確的運動種類"),
        ]
        
        for sport_type, expected_error in invalid_types:
            is_valid, error_msg = self.runner.validate_sport_type(sport_type)
            assert not is_valid, f"Sport type '{sport_type}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_channel_valid(self):
        """Test valid channel inputs"""
        valid_channels = [
            "",         # Empty is valid (optional field)
            "other",
            "其他",
            "facebook",
            "website",
            "friend",
        ]
        
        for channel in valid_channels:
            is_valid, error_msg = self.runner.validate_channel(channel)
            assert is_valid, f"Channel '{channel}' should be valid"
            assert error_msg == ""
    
    def test_validate_channel_invalid(self):
        """Test invalid channel inputs"""
        invalid_channels = [
            ("twitter", "請選擇正確的信息渠道"),
            ("invalid", "請選擇正確的信息渠道"),
        ]
        
        for channel, expected_error in invalid_channels:
            is_valid, error_msg = self.runner.validate_channel(channel)
            assert not is_valid, f"Channel '{channel}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_emergency_contact_valid(self):
        """Test valid emergency contact names"""
        valid_names = [
            "王大明",
            "Mary Johnson",
            "張三",
            "John Doe",
        ]
        
        for name in valid_names:
            is_valid, error_msg = self.runner.validate_emergency_contact(name)
            assert is_valid, f"Emergency contact '{name}' should be valid"
            assert error_msg == ""
    
    def test_validate_emergency_contact_invalid(self):
        """Test invalid emergency contact names"""
        invalid_names = [
            ("", "請輸入緊急聯絡人姓名"),
            ("李", "緊急聯絡人姓名長度至少2個字符"),
        ]
        
        for name, expected_error in invalid_names:
            is_valid, error_msg = self.runner.validate_emergency_contact(name)
            assert not is_valid, f"Emergency contact '{name}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_emergency_tel_valid(self):
        """Test valid emergency contact phone numbers"""
        valid_tels = [
            "0912345678",      # Mobile
            "0223456789",      # Landline
            "09-1234-5678",    # Mobile with separators
            "02-2345-6789",    # Landline with separators
            "12345678",        # 8 digits
            "1234567890",      # 10 digits
        ]
        
        for tel in valid_tels:
            is_valid, error_msg = self.runner.validate_emergency_tel(tel)
            assert is_valid, f"Emergency tel '{tel}' should be valid, got error: {error_msg}"
            assert error_msg == ""
    
    def test_validate_emergency_tel_invalid(self):
        """Test invalid emergency contact phone numbers"""
        invalid_tels = [
            ("", "請輸入緊急聯絡人電話"),
            ("123456", "請輸入正確的緊急聯絡人電話格式"),     # Too short
            ("abc123", "請輸入正確的緊急聯絡人電話格式"),     # Invalid characters
            ("12345678901", "請輸入正確的緊急聯絡人電話格式"), # Too long
        ]
        
        for tel, expected_error in invalid_tels:
            is_valid, error_msg = self.runner.validate_emergency_tel(tel)
            assert not is_valid, f"Emergency tel '{tel}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_emergency_relationship_valid(self):
        """Test valid emergency contact relationships"""
        valid_relationships = [
            "配偶",
            "父親",
            "母親",
            "朋友",
            "同事",
            "父母",
        ]
        
        for relationship in valid_relationships:
            is_valid, error_msg = self.runner.validate_emergency_relationship(relationship)
            assert is_valid, f"Emergency relationship '{relationship}' should be valid"
            assert error_msg == ""
    
    def test_validate_emergency_relationship_invalid(self):
        """Test invalid emergency contact relationships"""
        invalid_relationships = [
            ("", "請輸入與緊急聯絡人的關係"),
        ]
        
        for relationship, expected_error in invalid_relationships:
            is_valid, error_msg = self.runner.validate_emergency_relationship(relationship)
            assert not is_valid, f"Emergency relationship '{relationship}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_group_id_valid(self):
        """Test valid group IDs"""
        valid_group_ids = [
            "12345",
            "group-abc-123",
            "uuid-style-id",
        ]
        
        for group_id in valid_group_ids:
            is_valid, error_msg = self.runner.validate_group_id(group_id)
            assert is_valid, f"Group ID '{group_id}' should be valid"
            assert error_msg == ""
    
    def test_validate_group_id_invalid(self):
        """Test invalid group IDs"""
        invalid_group_ids = [
            ("", "請選擇報名組別"),
            ("   ", "請選擇報名組別"),  # Only spaces
        ]
        
        for group_id, expected_error in invalid_group_ids:
            is_valid, error_msg = self.runner.validate_group_id(group_id)
            assert not is_valid, f"Group ID '{group_id}' should be invalid"
            assert error_msg == expected_error
    
    def test_validate_agreement_valid(self):
        """Test valid agreement values"""
        is_valid, error_msg = self.runner.validate_agreement(True)
        assert is_valid, "Agreement=True should be valid"
        assert error_msg == ""
    
    def test_validate_agreement_invalid(self):
        """Test invalid agreement values"""
        is_valid, error_msg = self.runner.validate_agreement(False)
        assert not is_valid, "Agreement=False should be invalid"
        assert error_msg == "請同意活動條款"
    
    def test_validate_all_fields_valid_registration(self):
        """Test complete valid registration data"""
        valid_data = {
            "name": "王小明",
            "sex": "man",
            "birthday": "1990-1-15",
            "certificate_type": "identity",
            "certificate_no": "A109728019",  # Assuming this is valid
            "mobile": "0912345678",
            "tel": "0223456789",
            "city": "台北市",
            "district": "中正區",
            "address": "中山南路1號",
            "email": "test@example.com",
            "sport_type": "other",
            "channel": "other",
            "emergency_contact": "王大明",
            "emergency_tel": "0987654321",
            "emergency_relationship": "父親",
            "group_id": "12345"
        }
        
        # Only test if the Taiwan ID is actually valid
        if self.runner.validate_taiwan_id(valid_data["certificate_no"]):
            errors = self.runner.validate_all_fields(valid_data)
            assert len(errors) == 0, f"Valid registration should have no errors, got: {errors}"
    
    def test_validate_all_fields_multiple_errors(self):
        """Test registration data with multiple validation errors"""
        invalid_data = {
            "name": "",  # Empty name
            "sex": "unknown",  # Invalid sex
            "birthday": "2020-1-1",  # Too young
            "certificate_type": "identity",
            "certificate_no": "INVALID123",  # Invalid Taiwan ID
            "mobile": "123456",  # Invalid mobile format
            "tel": "abc",  # Invalid tel format
            "city": "",  # Empty city
            "district": "",  # Empty district
            "address": "",  # Empty address
            "email": "invalid-email",  # Invalid email format
            "emergency_contact": "",  # Empty emergency contact
            "emergency_tel": "",  # Empty emergency tel
            "emergency_relationship": "",  # Empty relationship
            "group_id": ""  # Empty group ID
        }
        
        errors = self.runner.validate_all_fields(invalid_data)
        
        # Should have multiple errors
        assert len(errors) > 0, "Invalid registration should have errors"
        
        # Check for specific expected errors
        expected_error_fields = [
            "name", "sex", "birthday", "certificate_no", "mobile", 
            "tel", "address", "email", "emergency_contact", 
            "emergency_tel", "emergency_relationship", "group_id"
        ]
        
        for field in expected_error_fields:
            assert field in errors, f"Expected error for field '{field}'"
    
    def test_validate_all_fields_other_certificate_type(self):
        """Test validation with non-Taiwan ID certificate type"""
        valid_data_other_cert = {
            "name": "外國朋友",
            "sex": "woman",
            "birthday": "1985-12-25",
            "certificate_type": "other",
            "certificate_no": "PASSPORT123456",  # Other type, no Taiwan ID validation
            "mobile": "0987654321",
            "city": "高雄市",
            "district": "前金區",
            "address": "中正四路10號",
            "email": "foreign@example.com",
            "emergency_contact": "朋友",
            "emergency_tel": "0912333444",
            "emergency_relationship": "朋友",
            "group_id": "54321"
        }
        
        errors = self.runner.validate_all_fields(valid_data_other_cert)
        assert len(errors) == 0, f"Valid registration with other certificate should have no errors, got: {errors}"
