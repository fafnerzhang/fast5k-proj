#!/usr/bin/env python3
"""
Test request logging functionality using pytest
"""

import pytest
import json
import time
from pathlib import Path
from fast5k.core.register_runner import TaiwanRunnerRegistration
from fast5k.utils import RequestLogger


class TestRequestLogging:
    """Test class for HTTP request logging functionality"""
    
    @pytest.fixture
    def logger(self):
        """Create a test logger instance"""
        # Use a test database in memory or temp location
        test_db_path = Path("test_requests.db")
        logger = RequestLogger(str(test_db_path))
        yield logger
        # Cleanup - remove test database after test
        if test_db_path.exists():
            test_db_path.unlink()
    
    @pytest.fixture
    def runner(self):
        """Create a TaiwanRunnerRegistration instance with logging enabled"""
        # Create a runner with a test-specific logger
        runner = TaiwanRunnerRegistration(enable_logging=True)
        # Replace with a test-specific logger to avoid interference
        test_db_path = Path("test_runner_requests.db")
        runner.logger = RequestLogger(str(test_db_path))
        
        yield runner
        
        # Cleanup - remove test database after test
        if test_db_path.exists():
            test_db_path.unlink()
    
    def test_standalone_logger(self, logger):
        """Test the standalone logger functionality"""
        print("\n🧪 Testing standalone logger...")
        
        # Log a test request
        request_id = logger.log_request(
            method="POST",
            url="https://example.com/api/test",
            headers={"Content-Type": "application/json", "User-Agent": "Test"},
            payload={"name": "張小明", "email": "test@example.com"},
            status_code=200,
            response_data={"success": True, "message": "測試成功"},
            duration_ms=150,
            success=True
        )
        
        assert request_id is not None
        assert isinstance(request_id, int)
        assert request_id > 0
        
        print(f"✅ Logged test request with ID: {request_id}")
        
        # Test retrieving the logged request
        recent_requests = logger.get_recent_requests(1)
        assert len(recent_requests) == 1
        
        logged_request = recent_requests[0]
        assert logged_request['method'] == "POST"
        assert logged_request['url'] == "https://example.com/api/test"
        assert logged_request['status_code'] == 200
        assert logged_request['success'] == 1  # SQLite stores as integer
        assert logged_request['duration_ms'] == 150
        
        # Verify payload and response data are properly serialized
        payload_data = json.loads(logged_request['payload'])
        assert payload_data['name'] == "張小明"
        assert payload_data['email'] == "test@example.com"
        
        response_data = json.loads(logged_request['response_data'])
        assert response_data['success'] == True
        assert response_data['message'] == "測試成功"
    
    def test_logger_statistics(self, logger):
        """Test logger statistics functionality"""
        print("\n🧪 Testing logger statistics...")
        
        # Log multiple requests with different outcomes
        test_requests = [
            {"method": "GET", "url": "https://api.test.com/users", "status_code": 200, "success": True, "duration_ms": 100},
            {"method": "POST", "url": "https://api.test.com/login", "status_code": 401, "success": False, "duration_ms": 50},
            {"method": "GET", "url": "https://api.test.com/data", "status_code": 200, "success": True, "duration_ms": 200},
            {"method": "DELETE", "url": "https://api.test.com/user/1", "status_code": 404, "success": False, "duration_ms": 75}
        ]
        
        for req in test_requests:
            logger.log_request(
                method=req['method'],
                url=req['url'],
                headers={"Content-Type": "application/json"},
                status_code=req['status_code'],
                success=req['success'],
                duration_ms=req['duration_ms']
            )
        
        # Test statistics
        stats = logger.get_stats()
        
        assert stats['total_requests'] == 4
        assert stats['successful_requests'] == 2
        assert stats['failed_requests'] == 2
        assert stats['success_rate'] == 50.0
        assert stats['average_duration_ms'] == 106.25  # (100+50+200+75)/4
        
        # Test failed requests retrieval
        failed_requests = logger.get_failed_requests()
        assert len(failed_requests) >= 2  # At least our 2 failed requests
        
        # Test URL pattern search
        api_requests = logger.get_requests_by_url("%api.test.com%")
        assert len(api_requests) == 4  # All our test requests
        
        user_requests = logger.get_requests_by_url("%user%")
        assert len(user_requests) >= 2  # At least users and user/1 endpoints
    
    def test_logger_export_and_cleanup(self, logger):
        """Test export and cleanup functionality"""
        print("\n🧪 Testing export and cleanup...")
        
        # Add some test data
        for i in range(3):
            logger.log_request(
                method="GET",
                url=f"https://test.com/api/endpoint{i}",
                headers={"Content-Type": "application/json"},
                status_code=200,
                success=True,
                duration_ms=100 + i * 10
            )
        
        # Test export
        export_file = Path("test_export.json")
        try:
            exported_count = logger.export_logs(str(export_file), limit=2)
            assert exported_count == 2
            assert export_file.exists()
            
            # Verify exported data
            with open(export_file, 'r', encoding='utf-8') as f:
                exported_data = json.load(f)
            
            assert len(exported_data) == 2
            assert all('method' in req for req in exported_data)
            assert all('url' in req for req in exported_data)
            
        finally:
            if export_file.exists():
                export_file.unlink()
        
        # Test cleanup (this won't delete anything since we just created the data)
        deleted_count = logger.clear_old_logs(days_to_keep=1)
        assert deleted_count == 0  # No old entries to delete
    
    @pytest.mark.integration
    def test_integrated_logging_with_registration(self, runner):
        """Test integrated logging with TaiwanRunnerRegistration"""
        print("\n🧪 Testing integrated logging with TaiwanRunnerRegistration...")
        
        # Verify logger is enabled
        assert runner.logger is not None
        assert isinstance(runner.logger, RequestLogger)
        
        # Get initial request count (should be 0 for test database)
        initial_stats = runner.logger.get_stats()
        initial_count = initial_stats['total_requests']
        assert initial_count == 0, "Test database should start empty"
        
        print("📡 Testing get_active_info with logging...")
        active_info = runner.get_active_info()
        
        # Check that request was logged
        updated_stats = runner.logger.get_stats()
        assert updated_stats['total_requests'] == 1
        
        recent_requests = runner.logger.get_recent_requests(1)
        assert len(recent_requests) == 1
        
        last_request = recent_requests[0]
        assert last_request['method'] == "GET"
        assert "GetActive" in last_request['url']
        assert last_request['status_code'] == 200
        assert last_request['success'] == 1
        
        print(f"✅ get_active_info logged successfully: {last_request['url']}")
        
        if active_info:
            print("📡 Testing get_groups with logging...")
            groups = runner.get_groups()
            
            # Check that another request was logged
            updated_stats = runner.logger.get_stats()
            assert updated_stats['total_requests'] == 2
            
            recent_requests = runner.logger.get_recent_requests(2)
            assert len(recent_requests) == 2
            
            # Find the get_groups request (should be POST to getgroup)
            groups_request = None
            for req in recent_requests:
                if "getgroup" in req['url']:
                    groups_request = req
                    break
            
            assert groups_request is not None, "get_groups request not found"
            assert groups_request['method'] == "POST"
            assert groups_request['status_code'] == 200
            
            print(f"✅ get_groups logged successfully: {groups_request['url']}")
        else:
            print("⚠️  get_active_info returned no data, but request was logged")
    
    def test_logging_disabled(self):
        """Test that logging can be disabled"""
        print("\n🧪 Testing disabled logging...")
        
        runner = TaiwanRunnerRegistration(enable_logging=False)
        assert runner.logger is None
        
        # This should work without errors even with logging disabled
        active_info = runner.get_active_info()
        # Just verify no exceptions are raised
        print("✅ Disabled logging works correctly")
    
    def test_error_logging(self, logger):
        """Test logging of failed requests"""
        print("\n🧪 Testing error logging...")
        
        # Log a request with error
        error_message = "Connection timeout"
        logger.log_request(
            method="POST",
            url="https://example.com/api/fail",
            headers={"Content-Type": "application/json"},
            payload={"test": "data"},
            status_code=None,  # No response received
            response_data=None,
            duration_ms=5000,
            success=False,
            error_message=error_message
        )
        
        # Verify error logging
        failed_requests = logger.get_failed_requests(1)
        assert len(failed_requests) >= 1
        
        failed_request = failed_requests[0]
        assert failed_request['success'] == 0
        assert failed_request['error_message'] == error_message
        assert failed_request['status_code'] is None
        
        print("✅ Error logging works correctly")
    
    @pytest.mark.skip(reason="Manual test for checking database location")
    def test_database_location(self):
        """Manual test to verify database location"""
        logger = RequestLogger()
        expected_path = Path(__file__).parent.parent / "logs" / "requests.db"
        assert Path(logger.db_path) == expected_path
        print(f"✅ Database location: {logger.db_path}")


if __name__ == "__main__":
    # Allow running this test file directly for development
    pytest.main([__file__, "-v", "-s"])
