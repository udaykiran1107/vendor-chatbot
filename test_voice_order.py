#!/usr/bin/env python3
"""
Test voice order processing functionality
"""

import requests
import json
import base64
import os

def test_voice_endpoint():
    """Test the voice endpoint with a mock audio file"""
    print("🎤 Testing Voice Order Processing")
    
    # Create a small mock audio file (empty for testing)
    mock_audio = b"mock_audio_data_for_testing" * 100  # Make it larger than 1KB
    audio_base64 = base64.b64encode(mock_audio).decode('utf-8')
    
    test_data = {
        'audio_data': audio_base64,
        'vendor_id': 'VND-TEST123',
        'vendor_name': 'Test Vendor',
        'chat_history': []
    }
    
    try:
        response = requests.post(
            'http://127.0.0.1:8787/chat/voice',
            json=test_data,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if response.status_code == 200:
            print("✅ Voice endpoint is working!")
        else:
            print(f"❌ Voice endpoint returned error: {result.get('error', 'Unknown error')}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Server not running - start with: python backend/app.py")
    except Exception as e:
        print(f"❌ Error testing voice endpoint: {e}")

def test_voice_processing_logic():
    """Test the voice processing logic directly"""
    print("\n🧪 Testing Voice Processing Logic")
    
    try:
        import sys
        sys.path.append('backend')
        from vendor_chatbot import process_vendor_message_unified
        
        # Test with a voice order
        test_transcription = "I want 20 crates of Pepsi and 10 boxes of Lays"
        
        response_text, extracted_actions = process_vendor_message_unified(
            test_transcription, 
            vendor_id="VND-TEST123",
            vendor_name="Test Vendor",
            chat_history=[]
        )
        
        print(f"✅ Transcription processed successfully!")
        print(f"📝 Response: {response_text[:200]}...")
        print(f"🎯 Extracted Actions: {len(extracted_actions)} actions")
        
        for i, action in enumerate(extracted_actions):
            print(f"   Action {i+1}: {action.get('type', 'unknown')}")
            
    except Exception as e:
        print(f"❌ Error testing voice processing logic: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_voice_processing_logic()
    test_voice_endpoint()
    print("\n🎉 Voice testing complete!")