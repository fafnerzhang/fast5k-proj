"""
Basic integration tests for Taiwan Runner Registration API
"""

import pytest
from fast5k.core.register_runner import TaiwanRunnerRegistration


@pytest.mark.integration
class TestRegistrationAPI:
    """Integration tests for the registration API"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.runner = TaiwanRunnerRegistration()
    
    def test_api_connectivity(self):
        """Test basic API connectivity"""
        # This test just checks if we can connect to the API
        # It doesn't require a valid active event
        try:
            response = self.runner.get_active_info()
            # Should either return data or None (if no active event)
            assert response is None or isinstance(response, dict)
        except Exception as e:
            pytest.fail(f"API connectivity test failed: {e}")
    
    def test_session_headers(self):
        """Test that session has required headers"""
        session = self.runner.session
        
        required_headers = [
            "accept",
            "accept-language",
            "content-type",
            "user-agent"
        ]
        
        for header in required_headers:
            assert header in session.headers, f"Missing required header: {header}"
        
        # Check specific header values
        assert "application/json" in session.headers["accept"]
        assert "zh-TW" in session.headers["accept-language"]
        assert "application/x-www-form-urlencoded" in session.headers["content-type"]
    
    def test_base_url_format(self):
        """Test base URL format"""
        assert self.runner.base_url.startswith("https://")
        assert "twrunnerapi.soonnet.org" in self.runner.base_url
        assert self.runner.base_url.endswith("/api")
    
    @pytest.mark.slow
    def test_get_active_info_structure(self):
        """Test active info response structure (if available)"""
        active_info = self.runner.get_active_info()
        
        if active_info is not None:
            # If we have active info, check its structure
            assert isinstance(active_info, dict)
            
            # Should have an 'active' key
            if 'active' in active_info and active_info['active'] is not None:
                active = active_info['active']
                assert isinstance(active, dict)
                assert 'id' in active  # Should have an ID
                assert self.runner.active_id == active['id']  # Should set the active_id
    
    @pytest.mark.slow
    def test_get_groups_when_active_available(self):
        """Test getting groups when active event is available"""
        # First get active info
        active_info = self.runner.get_active_info()
        
        if active_info is not None and self.runner.active_id is not None:
            # If we have an active event, try to get groups
            groups = self.runner.get_groups()
            
            if groups is not None:
                assert isinstance(groups, list)
                
                # Each group should have required fields
                for group in groups:
                    assert isinstance(group, dict)
                    assert 'groupId' in group
                    assert 'groupName' in group
                    assert 'status' in group
                    
                    # Status should be valid
                    assert group['status'] in ['Full', 'Available', 'Open']  # Common status values
    
    def test_certificate_validation_consistency(self):
        """Test that certificate validation is consistent"""
        test_cases = [
            ("A109728019", "identity"),  # Known good Taiwan ID
            ("PASSPORT123", "other"),     # Other certificate type
        ]
        
        for cert_no, cert_type in test_cases:
            # Run validation multiple times
            results = []
            for _ in range(3):
                is_valid, error_msg = self.runner.validate_certificate_no(cert_no, cert_type)
                results.append((is_valid, error_msg))
            
            # All results should be identical
            first_result = results[0]
            for result in results[1:]:
                assert result == first_result, f"Inconsistent validation for {cert_no}"
