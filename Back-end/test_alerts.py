#!/usr/bin/env python3
"""
Test script to verify the alerts endpoint is working correctly
"""

import requests
import json

def test_alerts_endpoint():
    """Test the /alerts endpoint"""
    try:
        response = requests.get("http://localhost:8000/alerts")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Number of alerts: {len(data)}")
            print("Sample alert structure:")
            if data:
                print(json.dumps(data[0], indent=2, default=str))
            else:
                print("No alerts found")
            return True
        else:
            print(f"Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Connection error: {e}")
        return False

if __name__ == "__main__":
    print("Testing alerts endpoint...")
    success = test_alerts_endpoint()
    if success:
        print("✅ Alerts endpoint is working correctly!")
    else:
        print("❌ Alerts endpoint has issues")
