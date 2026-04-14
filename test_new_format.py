#!/usr/bin/env python3
"""
Test script to verify the new JSON format handling in mem0
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'mem0'))

from mem0.memory.utils import normalize_facts

def test_new_format_handling():
    """Test that the new format with 'content' key is handled correctly"""
    
    # Test old format (backward compatibility)
    old_format = [
        "plain string fact",
        {"fact": "User likes Python"},
        {"text": "User is a developer"},
        {"fact": "Another fact"}
    ]
    
    result_old = normalize_facts(old_format)
    expected_old = ["plain string fact", "User likes Python", "User is a developer", "Another fact"]
    print(f"Old format result: {result_old}")
    print(f"Expected old format: {expected_old}")
    assert result_old == expected_old
    
    # Test new format with content key
    new_format = [
        {"content": "User likes Python", "user_id": "user123", "category": "preferences"},
        {"content": "User is a developer", "user_id": "user123", "category": "profession"},
        {"content": "Another fact", "priority": "high", "source": "user_input"}
    ]
    
    result_new = normalize_facts(new_format)
    expected_new = ["User likes Python", "User is a developer", "Another fact"]
    print(f"New format result: {result_new}")
    print(f"Expected new format: {expected_new}")
    assert result_new == expected_new
    
    # Test mixed format
    mixed_format = [
        "plain string fact",
        {"fact": "User likes Python"},
        {"content": "User is a developer", "user_id": "user123", "category": "profession"},
        {"text": "Another fact"}
    ]
    
    result_mixed = normalize_facts(mixed_format)
    expected_mixed = ["plain string fact", "User likes Python", "User is a developer", "Another fact"]
    print(f"Mixed format result: {result_mixed}")
    print(f"Expected mixed format: {expected_mixed}")
    assert result_mixed == expected_mixed
    
    print("All tests passed!")

if __name__ == "__main__":
    test_new_format_handling()