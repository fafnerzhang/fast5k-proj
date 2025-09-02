#!/usr/bin/env python3
"""
Test script for Taiwan Runner Registration
"""

import json
from fast5k.core.register_runner import TaiwanRunnerRegistration


def test_get_active_and_groups():
    """Test getting active event and groups"""
    print("=== Testing Active Event and Groups Retrieval ===")
    
    runner = TaiwanRunnerRegistration()
    
    # Get active event
    print("Getting active event...")
    active_info = runner.get_active_info()
    
    if active_info:
        active_name = active_info['active'].get('activeName', 'N/A')
        print(f"✅ Active event found: {active_name}")
        print(f"   Active ID: {runner.active_id}")
        print(f"   Sign Up Status: {active_info['active'].get('signUpStatus')}")
        
        # Get groups
        print("\nGetting groups...")
        groups = runner.get_groups()
        
        if groups:
            print(f"✅ Found {len(groups)} groups")
            for group in groups:
                status = "FULL" if group["status"] == "Full" else "AVAILABLE"
                print(f"   - {group['groupName']} ({status})")
                print(f"     Group ID: {group['groupId']}")
        else:
            print("❌ Failed to get groups")
    else:
        print("❌ Failed to get active event")


def test_registration_check():
    """Test registration check functionality"""
    print("\n=== Testing Registration Check ===")
    
    runner = TaiwanRunnerRegistration()
    
    # First get active event
    active_info = runner.get_active_info()
    if not active_info:
        print("❌ Cannot test without active event")
        return
    
    # Test with sample data
    test_data = {
        "certificate_type": "identity",
        "certificate_no": "A109728019",
        "email": "test@example.com"
    }
    
    print(f"Checking registration for:")
    print(f"  Certificate: {test_data['certificate_type']} - {test_data['certificate_no']}")
    print(f"  Email: {test_data['email']}")
    
    result = runner.check_registration(
        test_data["certificate_type"],
        test_data["certificate_no"],
        test_data["email"]
    )
    
    if result:
        print("✅ Registration check passed (user can register)")
    else:
        print("❌ Registration check failed (user already registered or other issue)")


def test_taiwan_id_validation():
    """Test Taiwan ID validation"""
    print("\n=== Testing Taiwan ID Validation ===")
    
    runner = TaiwanRunnerRegistration()
    
    test_ids = [
        ("A123456789", False),  # Invalid
        ("A109728019", True),   # Should be valid based on registeruser.md
        ("M120675371", True),   # Valid example from register.js
        ("", False),            # Empty
        ("123456789", False),   # No letter
        ("ABCDEFGHIJ", False)   # All letters
    ]
    
    for test_id, expected in test_ids:
        result = runner.validate_taiwan_id(test_id)
        status = "✅" if result == expected else "❌"
        print(f"{status} {test_id or '(empty)'}: {result} (expected: {expected})")


def main():
    """Run all tests"""
    try:
        test_get_active_and_groups()
        test_registration_check()
        test_taiwan_id_validation()
        
        print("\n=== Test Summary ===")
        print("All tests completed. Check the output above for results.")
        
    except Exception as e:
        print(f"Test failed with exception: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
