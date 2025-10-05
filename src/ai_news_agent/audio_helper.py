#!/usr/bin/env python3
"""
Audio Helper for Voice-Enabled AI News Curator
Provides utilities for audio recording, testing, and voice interaction setup.
"""

import os
import sys
import time
import sounddevice as sd
import numpy as np
import librosa
from pathlib import Path

# Add the src directory to the Python path
current_dir = Path(__file__).parent
src_dir = current_dir.parent
sys.path.insert(0, str(src_dir))

from ai_news_agent.tools.speech_to_text_tool import SpeechToTextTool
from ai_news_agent.tools.text_to_speech_tool import TextToSpeechTool


def test_microphone():
    """Test microphone functionality."""
    print("🎤 Testing microphone...")
    
    try:
        # Test recording for 3 seconds
        duration = 3
        sample_rate = 16000
        
        print(f"Recording for {duration} seconds... Speak now!")
        
        audio_data = sd.rec(
            int(duration * sample_rate), 
            samplerate=sample_rate, 
            channels=1, 
            dtype=np.float32
        )
        sd.wait()
        
        # Check audio level
        max_level = np.max(np.abs(audio_data))
        print(f"✅ Microphone test completed. Max audio level: {max_level:.3f}")
        
        if max_level < 0.01:
            print("⚠️  Warning: Very low audio level detected. Check your microphone.")
        else:
            print("✅ Microphone is working properly.")
        
        return True
        
    except Exception as e:
        print(f"❌ Microphone test failed: {e}")
        return False


def test_speakers():
    """Test speaker functionality."""
    print("🔊 Testing speakers...")
    
    try:
        # Generate a test tone
        duration = 1
        sample_rate = 44100
        frequency = 440  # A4 note
        
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        tone = 0.3 * np.sin(2 * np.pi * frequency * t)
        
        print("Playing test tone...")
        sd.play(tone, sample_rate)
        sd.wait()
        
        print("✅ Speaker test completed.")
        return True
        
    except Exception as e:
        print(f"❌ Speaker test failed: {e}")
        return False


def test_speech_to_text():
    """Test speech-to-text functionality."""
    print("🗣️ Testing speech-to-text...")
    
    try:
        stt_tool = SpeechToTextTool()
        
        print("Recording for 5 seconds... Please speak clearly.")
        result = stt_tool._run(duration=5.0)
        
        if "error" in result.lower():
            print(f"❌ Speech-to-text test failed: {result}")
            return False
        
        print(f"✅ Speech-to-text test completed.")
        print(f"Transcribed text: {result}")
        return True
        
    except Exception as e:
        print(f"❌ Speech-to-text test failed: {e}")
        return False


def test_text_to_speech():
    """Test text-to-speech functionality."""
    print("🔊 Testing text-to-speech...")
    
    try:
        tts_tool = TextToSpeechTool()
        
        test_text = "Hello! This is a test of the text-to-speech functionality. If you can hear this, the system is working correctly."
        
        print("Generating speech...")
        result = tts_tool._run(
            text=test_text,
            play_audio=True,
            save_audio=True
        )
        
        if "error" in result.lower():
            print(f"❌ Text-to-speech test failed: {result}")
            return False
        
        print(f"✅ Text-to-speech test completed.")
        print(f"Result: {result}")
        return True
        
    except Exception as e:
        print(f"❌ Text-to-speech test failed: {e}")
        return False


def record_voice_command():
    """Record a voice command for testing."""
    print("🎤 Recording voice command...")
    
    try:
        stt_tool = SpeechToTextTool()
        
        print("Speak your command now (recording for 10 seconds)...")
        result = stt_tool._run(duration=10.0)
        
        if "error" in result.lower():
            print(f"❌ Voice recording failed: {result}")
            return None
        
        print(f"✅ Voice command recorded.")
        print(f"Command: {result}")
        return result
        
    except Exception as e:
        print(f"❌ Voice recording failed: {e}")
        return None


def test_voice_interaction():
    """Test complete voice interaction flow."""
    print("🎤🔊 Testing complete voice interaction...")
    
    try:
        stt_tool = SpeechToTextTool()
        tts_tool = TextToSpeechTool()
        
        # Record voice input
        print("Step 1: Recording your voice input...")
        voice_input = stt_tool._run(duration=8.0)
        
        if "error" in voice_input.lower():
            print(f"❌ Voice input failed: {voice_input}")
            return False
        
        print(f"✅ Voice input: {voice_input}")
        
        # Generate voice response
        print("Step 2: Generating voice response...")
        response_text = f"I heard you say: {voice_input}. This is a test of the complete voice interaction system."
        
        result = tts_tool._run(
            text=response_text,
            play_audio=True,
            save_audio=True
        )
        
        if "error" in result.lower():
            print(f"❌ Voice response failed: {result}")
            return False
        
        print(f"✅ Voice interaction test completed.")
        print(f"Response: {result}")
        return True
        
    except Exception as e:
        print(f"❌ Voice interaction test failed: {e}")
        return False


def run_full_test_suite():
    """Run the complete test suite for voice functionality."""
    print("🧪 Running Voice Functionality Test Suite")
    print("=" * 60)
    
    tests = [
        ("Microphone", test_microphone),
        ("Speakers", test_speakers),
        ("Speech-to-Text", test_speech_to_text),
        ("Text-to-Speech", test_text_to_speech),
        ("Voice Interaction", test_voice_interaction)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n--- Testing {test_name} ---")
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Results Summary:")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Voice functionality is ready.")
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
    
    return results


def main():
    """Main entry point for audio helper."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Audio Helper for Voice-Enabled AI News Curator")
    parser.add_argument("--test", choices=["mic", "speakers", "stt", "tts", "interaction", "all"], 
                       default="all", help="Test to run")
    parser.add_argument("--record", action="store_true", help="Record a voice command")
    
    args = parser.parse_args()
    
    if args.record:
        record_voice_command()
    elif args.test == "mic":
        test_microphone()
    elif args.test == "speakers":
        test_speakers()
    elif args.test == "stt":
        test_speech_to_text()
    elif args.test == "tts":
        test_text_to_speech()
    elif args.test == "interaction":
        test_voice_interaction()
    elif args.test == "all":
        run_full_test_suite()


if __name__ == "__main__":
    main()
