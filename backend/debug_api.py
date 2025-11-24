#!/usr/bin/env python3
"""Debug script to test API communication"""

import requests
import json

API_URL = "http://127.0.0.1:8787"

print("=" * 70)
print("🔍 DEBUG: Testing API Communication")
print("=" * 70)

# Test 1: Health Check
print("\n1️⃣ Testing Health Check:")
print(f"   GET {API_URL}/health")

try:
    r = requests.get(f"{API_URL}/health", timeout=5)
    print(f"   Status: {r.status_code}")
    print(f"   Response: {r.json()}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    print("   → Backend is not running!")
    print("   → Run: python app.py")
    exit(1)

# Test 2: Registration
print("\n2️⃣ Testing Registration (Send OTP):")
print(f"   POST {API_URL}/vendor/register")

payload = {
    "name": "Test Vendor",
    "email": "allamudiu@gmail.com"
}

print(f"   Payload: {json.dumps(payload, indent=2)}")

try:
    r = requests.post(f"{API_URL}/vendor/register", json=payload, timeout=10)
    print(f"\n   Status: {r.status_code}")
    print(f"   Response:")
    print(f"   {json.dumps(r.json(), indent=2)}")
    
    if r.status_code == 200:
        data = r.json()
        if data.get("status") == "success":
            print("\n   ✅ OTP sent successfully!")
            print(f"   OTP: {data.get('otp')}")
        else:
            print(f"\n   ❌ Registration failed: {data.get('message')}")
    else:
        print(f"\n   ❌ Error: {r.status_code}")
        
except Exception as e:
    print(f"\n   ❌ Error: {e}")
    print("   → Backend might not be running")
    print("   → Check if: python app.py is running")
    exit(1)

print("\n" + "=" * 70)
print("✅ API Test Complete")
print("=" * 70)