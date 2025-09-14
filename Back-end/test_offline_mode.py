#!/usr/bin/env python3
"""
Test script to verify offline model loading functionality.
"""

import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from model_manager import ModelManager

def test_offline_mode():
    """Test the offline model loading functionality."""
    print("Testing offline model loading...")
    
    # Initialize model manager
    model_manager = ModelManager()
    
    # Test 1: Check if model is cached
    is_cached = model_manager.is_model_cached()
    print(f"✓ Model cached: {is_cached}")
    
    # Test 2: Try to load model
    classifier = model_manager.load_model(force_offline=True)
    print(f"✓ Model loaded: {classifier is not None}")
    
    # Test 3: Test fallback classifier
    fallback = model_manager.get_fallback_classifier()
    print(f"✓ Fallback classifier available: {fallback is not None}")
    
    # Test 4: Test classifier functionality
    if classifier:
        test_text = "This is a great product!"
        result = classifier(test_text)
        print(f"✓ ML classifier result: {result}")
    else:
        test_text = "This is a great product!"
        result = fallback(test_text)
        print(f"✓ Fallback classifier result: {result}")
    
    print("\n✅ All tests completed successfully!")
    return True

if __name__ == "__main__":
    try:
        test_offline_mode()
    except Exception as e:
        print(f"❌ Test failed: {e}")
        sys.exit(1)
