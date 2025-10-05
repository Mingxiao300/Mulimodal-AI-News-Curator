from typing import Type, Optional
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
import whisper
import sounddevice as sd
import numpy as np
import tempfile
import os
from datetime import datetime
import librosa
import soundfile as sf


class SpeechToTextInput(BaseModel):
    """Input schema for SpeechToTextTool."""
    duration: float = Field(5.0, description="Duration in seconds to record audio.")
    sample_rate: int = Field(16000, description="Sample rate for audio recording.")
    language: str = Field("en", description="Language code for transcription (e.g., 'en', 'es', 'fr').")
    model_size: str = Field("base", description="Whisper model size: tiny, base, small, medium, large.")
    save_audio: bool = Field(True, description="Whether to save the recorded audio to outputs folder.")


class SpeechToTextTool(BaseTool):
    name: str = "speech_to_text"
    description: str = (
        "Record audio from microphone and convert speech to text using OpenAI Whisper. "
        "Returns the transcribed text from the audio input."
    )
    args_schema: Type[BaseModel] = SpeechToTextInput

    def __init__(self):
        super().__init__()
        self._whisper_model = None
        self._current_model_size = None

    def _load_model(self, model_size: str = "base"):
        """Load Whisper model for transcription."""
        try:
            print(f"🔄 Loading Whisper model: {model_size}")
            self._whisper_model = whisper.load_model(model_size)
            print(f"✅ Whisper model loaded successfully")
        except Exception as e:
            print(f"❌ Error loading Whisper model: {e}")
            self._whisper_model = None

    def _run(self, duration: float = 5.0, sample_rate: int = 16000, language: str = "en", model_size: str = "base", save_audio: bool = True) -> str:
        """Record audio and convert to text."""
        try:
            # Load model if not already loaded or if model size changed
            if self._whisper_model is None or model_size != self._current_model_size:
                self._load_model(model_size)
                self._current_model_size = model_size

            if self._whisper_model is None:
                return "Error: Could not load Whisper model for speech recognition."

            print(f"🎤 Recording audio for {duration} seconds...")
            print("Speak now...")
            
            # Record audio
            audio_data = self._record_audio(duration, sample_rate)
            
            if audio_data is None or len(audio_data) == 0:
                return "Error: No audio data recorded. Please check your microphone."

            # Save audio to outputs folder if requested
            if save_audio:
                self._save_audio_to_outputs(audio_data, sample_rate)

            print("🔄 Processing audio with Whisper...")
            
            # Transcribe audio
            result = self._whisper_model.transcribe(
                audio_data, 
                language=language if language != "auto" else None,
                fp16=False  # Use fp32 for better compatibility
            )
            
            transcribed_text = result["text"].strip()
            
            if not transcribed_text:
                return "No speech detected in the audio. Please try speaking louder or closer to the microphone."
            
            print(f"✅ Transcription: {transcribed_text}")
            return transcribed_text
            
        except Exception as e:
            error_msg = f"Error in speech-to-text conversion: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg

    def _record_audio(self, duration: float, sample_rate: int) -> Optional[np.ndarray]:
        """Record audio from microphone."""
        try:
            # Record audio
            audio_data = sd.rec(
                int(duration * sample_rate), 
                samplerate=sample_rate, 
                channels=1, 
                dtype=np.float32
            )
            sd.wait()  # Wait until recording is finished
            
            # Normalize audio
            audio_data = audio_data.flatten()
            
            # Check if audio is not silent
            if np.max(np.abs(audio_data)) < 0.01:
                print("⚠️ Warning: Very low audio level detected")
                return None
                
            return audio_data
            
        except Exception as e:
            print(f"❌ Error recording audio: {e}")
            return None

    def _save_audio_to_outputs(self, audio_data: np.ndarray, sample_rate: int) -> str:
        """Save recorded audio to outputs folder."""
        try:
            # Ensure outputs directory exists
            outputs_dir = "outputs"
            os.makedirs(outputs_dir, exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"user_input_{timestamp}.wav"
            filepath = os.path.join(outputs_dir, filename)
            
            # Save audio as WAV file
            sf.write(filepath, audio_data, sample_rate)
            
            print(f"✅ User audio saved to: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"❌ Error saving audio: {e}")
            return ""

    def transcribe_audio_file(self, file_path: str, language: str = "en", model_size: str = "base") -> str:
        """Transcribe audio from a file."""
        try:
            if self._whisper_model is None or model_size != self._current_model_size:
                self._load_model(model_size)
                self._current_model_size = model_size

            if self._whisper_model is None:
                return "Error: Could not load Whisper model for speech recognition."

            print(f"🔄 Transcribing audio file: {file_path}")
            
            # Load and resample audio file
            audio_data, sr = librosa.load(file_path, sr=16000)
            
            # Transcribe
            result = self._whisper_model.transcribe(
                audio_data, 
                language=language if language != "auto" else None,
                fp16=False
            )
            
            transcribed_text = result["text"].strip()
            print(f"✅ File transcription: {transcribed_text}")
            return transcribed_text
            
        except Exception as e:
            error_msg = f"Error transcribing audio file: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg
