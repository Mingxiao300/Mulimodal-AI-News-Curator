from typing import Type, Optional
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
import os
import tempfile
import sounddevice as sd
import numpy as np
from datetime import datetime
import json


class TextToSpeechInput(BaseModel):
    """Input schema for TextToSpeechTool."""
    text: str = Field(..., description="Text to convert to speech.")
    voice_id: str = Field("21m00Tcm4TlvDq8ikWAM", description="ElevenLabs voice ID for speech synthesis.")
    model_id: str = Field("eleven_monolingual_v1", description="ElevenLabs model ID.")
    stability: float = Field(0.5, description="Voice stability (0.0 to 1.0).")
    similarity_boost: float = Field(0.5, description="Voice similarity boost (0.0 to 1.0).")
    save_audio: bool = Field(True, description="Whether to save audio to file.")
    play_audio: bool = Field(True, description="Whether to play audio immediately.")


class TextToSpeechTool(BaseTool):
    name: str = "text_to_speech"
    description: str = (
        "Convert text to speech using ElevenLabs API and optionally play the audio. "
        "Returns the path to the saved audio file or confirmation of playback."
    )
    args_schema: Type[BaseModel] = TextToSpeechInput

    def __init__(self):
        super().__init__()
        self._api_key = os.getenv("ELEVENLABS_API_KEY")
        self._base_url = "https://api.elevenlabs.io/v1"
        self._check_api_key()

    def _check_api_key(self):
        """Check if ElevenLabs API key is available."""
        if not self._api_key:
            print("⚠️ Warning: ELEVENLABS_API_KEY not found in environment variables.")
            print("   Please set your ElevenLabs API key: export ELEVENLABS_API_KEY='your-api-key'")
            print("   You can get a free API key at: https://elevenlabs.io/")
        else:
            print("✅ ElevenLabs API key found")

    def _run(self, text: str, voice_id: str = "21m00Tcm4TlvDq8ikWAM", model_id: str = "eleven_monolingual_v1", 
             stability: float = 0.5, similarity_boost: float = 0.5, save_audio: bool = True, play_audio: bool = True,
             filename: str = None, directory: str = None) -> str:
        """Convert text to speech and optionally play it."""
        try:
            if not self._api_key:
                return "Error: ElevenLabs API key not found. Please set ELEVENLABS_API_KEY environment variable."

            if not text.strip():
                return "Error: No text provided for speech synthesis."

            print(f"🔄 Converting text to speech: '{text[:50]}{'...' if len(text) > 50 else ''}'")
            
            # Generate speech
            audio_data = self._generate_speech(
                text, voice_id, model_id, stability, similarity_boost
            )
            
            if audio_data is None:
                return "Error: Failed to generate speech audio."

            # Save audio file if requested
            audio_file_path = None
            if save_audio:
                audio_file_path = self._save_audio_file(audio_data, text, filename, directory)
                if audio_file_path:
                    print(f"✅ Audio saved to: {audio_file_path}")

            # Play audio if requested
            if play_audio:
                print("🔊 Playing audio...")
                self._play_audio(audio_data)
                print("✅ Audio playback completed")

            if audio_file_path:
                return f"Speech generated successfully. Audio saved to: {audio_file_path}"
            else:
                return "Speech generated and played successfully."

        except Exception as e:
            error_msg = f"Error in text-to-speech conversion: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg

    def _generate_speech(self, text: str, voice_id: str, model_id: str, stability: float, similarity_boost: float) -> Optional[bytes]:
        """Generate speech using ElevenLabs API."""
        try:
            import requests
            
            url = f"{self._base_url}/text-to-speech/{voice_id}"
            
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self._api_key
            }
            
            data = {
                "text": text,
                "model_id": model_id,
                "voice_settings": {
                    "stability": stability,
                    "similarity_boost": similarity_boost
                }
            }
            
            response = requests.post(url, json=data, headers=headers)
            response.raise_for_status()
            
            return response.content
            
        except Exception as e:
            print(f"❌ Error generating speech: {e}")
            return None

    def _save_audio_file(self, audio_data: bytes, text: str, custom_filename: str = None, custom_directory: str = None) -> Optional[str]:
        """Save audio data to file."""
        try:
            # Use custom directory or default to outputs
            directory = custom_directory if custom_directory else "outputs"
            os.makedirs(directory, exist_ok=True)
            
            # Use custom filename or generate one
            if custom_filename:
                filename = custom_filename
            else:
                # Generate filename with timestamp
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                safe_text = "".join(c for c in text[:30] if c.isalnum() or c in (' ', '-', '_')).rstrip()
                filename = f"speech_{timestamp}_{safe_text}.mp3"
            
            filepath = os.path.join(directory, filename)
            
            with open(filepath, "wb") as f:
                f.write(audio_data)
            
            return filepath
            
        except Exception as e:
            print(f"❌ Error saving audio file: {e}")
            return None

    def _play_audio(self, audio_data: bytes):
        """Play audio data using sounddevice."""
        try:
            import io
            import librosa
            
            # Load audio from bytes
            audio_file = io.BytesIO(audio_data)
            audio_array, sample_rate = librosa.load(audio_file, sr=None)
            
            # Play audio
            sd.play(audio_array, sample_rate)
            sd.wait()  # Wait until playback is finished
            
        except Exception as e:
            print(f"❌ Error playing audio: {e}")
            # Fallback: try to save and play with system command
            try:
                temp_file = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
                temp_file.write(audio_data)
                temp_file.close()
                
                # Try to play with system command (macOS)
                os.system(f"afplay {temp_file.name}")
                os.unlink(temp_file.name)
                
            except Exception as fallback_error:
                print(f"❌ Fallback audio playback failed: {fallback_error}")

    def get_available_voices(self) -> str:
        """Get list of available voices from ElevenLabs."""
        try:
            if not self._api_key:
                return "Error: ElevenLabs API key not found."

            import requests
            
            url = f"{self._base_url}/voices"
            headers = {"xi-api-key": self._api_key}
            
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            voices_data = response.json()
            voices = voices_data.get("voices", [])
            
            voice_list = []
            for voice in voices:
                voice_info = f"ID: {voice['voice_id']}, Name: {voice['name']}, Category: {voice.get('category', 'Unknown')}"
                voice_list.append(voice_info)
            
            return f"Available voices:\n" + "\n".join(voice_list)
            
        except Exception as e:
            return f"Error fetching voices: {str(e)}"

    def speak_news_summary(self, summary_text: str, voice_id: str = "21m00Tcm4TlvDq8ikWAM", 
                          filename: str = None, directory: str = None) -> str:
        """Specialized method for speaking news summaries with appropriate voice settings."""
        try:
            # Use more stable settings for news reading
            return self._run(
                text=summary_text,
                voice_id=voice_id,
                stability=0.7,  # More stable for news reading
                similarity_boost=0.3,  # Less similarity boost for clarity
                save_audio=True,
                play_audio=True,
                filename=filename,
                directory=directory
            )
        except Exception as e:
            return f"Error speaking news summary: {str(e)}"
