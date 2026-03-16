#!/usr/bin/env python3
"""
Test script to simulate image upload to the Flask app
"""

import requests
import base64
import json
from PIL import Image
import io

def create_test_image():
    """Create a simple test image with text"""
    # Create a simple image with text
    img = Image.new('RGB', (400, 200), color='white')
    
    # Convert to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes = img_bytes.getvalue()
    
    # Convert to base64
    img_base64 = base64.b64encode(img_bytes).decode('utf-8')
    
    return img_base64

def test_image_upload():
    """Test the image upload endpoint"""
    
    # Create test image
    image_data = create_test_image()
    
    # Prepare request data
    data = {
        "image_data": image_data,
        "vendor_id": "VND-TEST123",
        "vendor_name": "Test Vendor",
        "chat_history": []
    }
    
    # Send request to Flask app
    try:
        print("🔍 Testing image upload endpoint...")
        response = requests.post(
            "http://127.0.0.1:8787/chat/image",
            json=data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Success!")
            print(f"Extracted Text: {result.get('extracted_text', 'None')}")
            print(f"Response: {result.get('response', 'None')}")
        else:
            print("❌ Error!")
            try:
                error_data = response.json()
                print(f"Error: {error_data.get('error', 'Unknown error')}")
            except:
                print(f"Raw response: {response.text}")
                
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to Flask app. Make sure it's running on http://127.0.0.1:8787")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_image_upload()