#!/usr/bin/env python3
"""
Test script to verify OpenAI Vision API is working
"""

import os
import base64
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def test_vision_api():
    """Test OpenAI Vision API with a simple image"""
    
    # Initialize client
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OpenAI API key not found")
        return False
    
    client = OpenAI(api_key=api_key)
    print("✅ OpenAI client initialized")
    
    # Create a simple test image (1x1 pixel red PNG)
    # This is a minimal valid PNG image in base64
    test_image_base64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg=="
    
    try:
        print("🔍 Testing Vision API...")
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "What do you see in this image?"
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{test_image_base64}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=100
        )
        
        result = response.choices[0].message.content
        print(f"✅ Vision API working! Response: {result}")
        return True
        
    except Exception as e:
        print(f"❌ Vision API error: {e}")
        return False

if __name__ == "__main__":
    test_vision_api()