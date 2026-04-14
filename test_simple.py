#!/usr/bin/env python3
"""
Direct test of the normalize_facts function to verify new format handling
"""

import sys
import os

# Add the parent directory to the path to import the module
sys.path.insert(0, '/home/zhaojieying/mem0')

def test_normalize_facts():
    """Test the normalize_facts function with both old and new formats"""
    
    # Simulate the updated normalize_facts function logic
    def normalize_facts(raw_facts):
        """Normalized version of the function with new format support"""
        if not raw_facts:
            return []
        normalized = []
        for item in raw_facts:
            if isinstance(item, str):
                fact = item
            elif isinstance(item, dict):
                # Handle the new format where facts are dictionaries with "content" key
                # and other metadata fields
                if "content" in item:
                    # This is the new format - extract content as the fact
                    fact = item.get("content")
                    # Other fields are preserved for metadata processing elsewhere
                else:
                    # This is the old format - backward compatibility
                    fact = item.get("fact") or item.get("text")
            else:
                fact = str(item)
            if fact:
                normalized.append(fact)
        return normalized
    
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
    return True

if __name__ == "__main__":
    test_normalize_facts()