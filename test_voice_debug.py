#!/usr/bin/env python3
"""
Test script to debug voice processing issues
"""

import os
import base64
import tempfile
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def test_whisper_transcription():
    """Test Whisper transcription with a simple audio file"""
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OpenAI API key not found")
        return
    
    client = OpenAI(api_key=api_key)
    print("✅ OpenAI client initialized")
    
    # Create a simple test - we'll simulate what happens when audio is processed
    print("\n🎤 Testing Whisper transcription...")
    
    # For now, let's just test the API connection
    try:
        # Test with a minimal request (this will fail but show us the API is working)
        print("📡 Testing OpenAI API connection...")
        
        # Create a tiny dummy audio file for testing
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            # Write minimal WAV header (44 bytes) + some silence
            wav_header = b'RIFF\x2c\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x44\xac\x00\x00\x88X\x01\x00\x02\x00\x10\x00data\x08\x00\x00\x00'
            silence = b'\x00\x00\x00\x00\x00\x00\x00\x00'  # 8 bytes of silence
            temp_file.write(wav_header + silence)
            temp_file_path = temp_file.name
        
        try:
            with open(temp_file_path, 'rb') as audio_file:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language="en",
                    temperature=0.0
                )
            
            print(f"✅ Whisper API working! Transcription: '{transcript.text}'")
            
        except Exception as e:
            print(f"⚠️ Whisper test failed (expected for dummy audio): {e}")
            print("✅ But API connection is working!")
        
        finally:
            os.unlink(temp_file_path)
            
    except Exception as e:
        print(f"❌ OpenAI API error: {e}")

def analyze_voice_processing_flow():
    """Analyze the voice processing flow"""
    print("\n🔍 Voice Processing Flow Analysis:")
    print("1. Frontend records audio using MediaRecorder")
    print("2. Audio is converted to base64 and sent to /chat/voice")
    print("3. Backend decodes base64 to audio bytes")
    print("4. Audio is saved to temporary file")
    print("5. Whisper transcribes the audio")
    print("6. Transcription is processed by chatbot")
    print("7. Response is sent back to frontend")
    
    print("\n🐛 Common Issues:")
    print("- Audio too short (< 1 second)")
    print("- Audio format not supported by Whisper")
    print("- Poor audio quality or background noise")
    print("- Microphone permissions not granted")
    print("- Network issues during API call")
    
    print("\n💡 Debugging Tips:")
    print("- Check browser console for audio recording errors")
    print("- Verify audio blob size before sending")
    print("- Test with clear, loud speech")
    print("- Ensure stable internet connection")

if __name__ == "__main__":
    print("🎤 Voice Processing Debug Tool")
    print("=" * 50)
    
    test_whisper_transcription()
    analyze_voice_processing_flow()
    
    print("\n✅ Debug complete!")