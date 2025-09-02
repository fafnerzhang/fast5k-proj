#!/usr/bin/env python3
"""
Unit tests for the datetime scheduling functionality
"""

import unittest
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock
import sys
import os

# Add the parent directory to sys.path so we can import from fast5k
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fast5k.main import wait_until_time, RegistrationConfig


class TestDateTimeScheduling(unittest.TestCase):
    """Test cases for datetime scheduling functionality"""
    
    def test_registration_config_start_time(self):
        """Test RegistrationConfig with start_time field"""
        # Test default (no start time)
        config = RegistrationConfig()
        self.assertIsNone(config.start_time)
        
        # Test with start time
        config = RegistrationConfig(start_time="09:00:00")
        self.assertEqual(config.start_time, "09:00:00")
    
    def test_registration_config_wait_if_scheduled(self):
        """Test the wait_if_scheduled method"""
        # Test without start_time (should return True immediately)
        config = RegistrationConfig()
        result = config.wait_if_scheduled()
        self.assertTrue(result)
        
        # Test with valid start_time (mock wait_until_time to avoid actual waiting)
        config = RegistrationConfig(start_time="09:00:00")
        with patch('fast5k.main.wait_until_time') as mock_wait:
            mock_wait.return_value = True
            result = config.wait_if_scheduled()
            self.assertTrue(result)
            mock_wait.assert_called_once_with("09:00:00")
        
        # Test with invalid start_time
        config = RegistrationConfig(start_time="invalid")
        with patch('fast5k.main.wait_until_time') as mock_wait:
            mock_wait.return_value = False
            result = config.wait_if_scheduled()
            self.assertFalse(result)
            mock_wait.assert_called_once_with("invalid")
    
    def test_parse_time_only_format(self):
        """Test parsing time-only format (HH:MM:SS and HH:MM)"""
        # Mock datetime.now to return a fixed time for consistent testing
        fixed_time = datetime(2025, 9, 2, 10, 0, 0)  # 10:00:00 AM
        
        with patch('fast5k.main.datetime') as mock_datetime:
            mock_datetime.now.return_value = fixed_time
            mock_datetime.strptime = datetime.strptime
            mock_datetime.combine = datetime.combine
            
            # Test HH:MM:SS format - future time today
            with patch('fast5k.main.time.sleep'):
                result = wait_until_time("14:30:00")
                self.assertTrue(result)
            
            # Test HH:MM format - future time today
            with patch('fast5k.main.time.sleep'):
                result = wait_until_time("14:30")
                self.assertTrue(result)
    
    def test_parse_full_datetime_format(self):
        """Test parsing full datetime format (YYYY-MM-DD HH:MM:SS)"""
        with patch('fast5k.main.time.sleep'):
            result = wait_until_time("2025-12-25 10:00:00")
            self.assertTrue(result)
    
    def test_past_time_handling(self):
        """Test that past times are scheduled for tomorrow"""
        fixed_time = datetime(2025, 9, 2, 14, 0, 0)  # 2:00 PM
        
        with patch('fast5k.main.datetime') as mock_datetime:
            mock_datetime.now.return_value = fixed_time
            mock_datetime.strptime = datetime.strptime
            mock_datetime.combine = datetime.combine
            
            with patch('fast5k.main.time.sleep'):
                # 10:00 AM is in the past, should be scheduled for tomorrow
                result = wait_until_time("10:00:00")
                self.assertTrue(result)
    
    def test_invalid_time_format(self):
        """Test handling of invalid time formats"""
        result = wait_until_time("invalid")
        self.assertFalse(result)
        
        result = wait_until_time("25:00:00")  # Invalid hour
        self.assertFalse(result)
        
        result = wait_until_time("")  # Empty string
        self.assertFalse(result)
    
    def test_past_datetime_handling(self):
        """Test that past datetime is handled correctly"""
        past_datetime = "2020-01-01 10:00:00"  # Definitely in the past
        result = wait_until_time(past_datetime)
        self.assertTrue(result)  # Should return True immediately for past times


if __name__ == '__main__':
    unittest.main()
