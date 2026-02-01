import os
import uuid
from typing import Optional, Tuple
import whisper
from utils.logger import logger
from config import settings

class VoiceService:
    """Voice intelligence service for speech-to-text and text-to-speech"""
    
    def __init__(self):
        self.whisper_model = None
        self.tts_engine = None
        self.audio_temp_dir = settings.AUDIO_TEMP_DIR
        os.makedirs(self.audio_temp_dir, exist_ok=True)
    
    def _load_whisper(self):
        """Lazy load Whisper model"""
        if self.whisper_model is None:
            logger.info(f"Loading Whisper model: {settings.WHISPER_MODEL}")
            self.whisper_model = whisper.load_model(settings.WHISPER_MODEL)
            logger.info("Whisper model loaded")
    
    def _load_tts(self):
        """Lazy load TTS engine"""
        if self.tts_engine is None:
            try:
                logger.info("Loading TTS engine...")
                # Try to use pyttsx3 (offline, cross-platform)
                import pyttsx3
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150)  # Speed
                self.tts_engine.setProperty('volume', 0.9)  # Volume
                logger.info("TTS engine loaded (pyttsx3)")
            except Exception as e:
                logger.warning(f"TTS not available: {str(e)}")
                logger.info("Voice output will be disabled. Install pyttsx3: pip install pyttsx3")
                self.tts_engine = None
    
    def transcribe_audio(self, audio_file_path: str, language: str = None) -> Tuple[str, str]:
        """
        Transcribe audio file to text using Whisper
        
        Args:
            audio_file_path: Path to audio file
            language: Optional language code (e.g., 'en', 'hi')
        
        Returns:
            Tuple of (transcribed_text, detected_language)
        """
        self._load_whisper()
        
        logger.info(f"Transcribing audio file: {audio_file_path}")
        
        try:
            # Transcribe with Whisper
            if language:
                result = self.whisper_model.transcribe(
                    audio_file_path,
                    language=language,
                    fp16=False
                )
            else:
                result = self.whisper_model.transcribe(
                    audio_file_path,
                    fp16=False
                )
            
            text = result['text'].strip()
            detected_language = result.get('language', 'unknown')
            
            logger.info(f"Transcription complete. Detected language: {detected_language}")
            logger.info(f"Transcribed text: {text[:100]}...")
            
            return text, detected_language
        
        except Exception as e:
            logger.error(f"Error transcribing audio: {str(e)}")
            raise
    
    def text_to_speech(self, text: str, language: str = 'en') -> Optional[str]:
        """
        Convert text to speech and save as audio file
        
        Args:
            text: Text to convert
            language: Language code
        
        Returns:
            Path to generated audio file, or None if failed
        """
        self._load_tts()
        
        if self.tts_engine is None:
            logger.warning("TTS engine not available")
            return None
        
        logger.info(f"Generating speech for text length: {len(text)}")
        
        try:
            # Generate unique filename
            audio_filename = f"tts_{uuid.uuid4().hex}.wav"
            audio_path = os.path.join(self.audio_temp_dir, audio_filename)
            
            # Generate speech using pyttsx3
            self.tts_engine.save_to_file(text, audio_path)
            self.tts_engine.runAndWait()
            
            logger.info(f"Generated audio file: {audio_path}")
            return audio_path
        
        except Exception as e:
            logger.error(f"Error generating speech: {str(e)}")
            return None
    
    def cleanup_old_audio_files(self, max_age_hours: int = 24):
        """
        Clean up old temporary audio files
        
        Args:
            max_age_hours: Maximum age of files to keep in hours
        """
        import time
        
        logger.info("Cleaning up old audio files...")
        
        try:
            current_time = time.time()
            max_age_seconds = max_age_hours * 3600
            
            deleted_count = 0
            for filename in os.listdir(self.audio_temp_dir):
                file_path = os.path.join(self.audio_temp_dir, filename)
                
                if os.path.isfile(file_path):
                    file_age = current_time - os.path.getmtime(file_path)
                    
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        deleted_count += 1
            
            logger.info(f"Deleted {deleted_count} old audio files")
        
        except Exception as e:
            logger.error(f"Error cleaning up audio files: {str(e)}")
    
    def save_uploaded_audio(self, audio_data: bytes, extension: str = '.wav') -> str:
        """
        Save uploaded audio data to temporary file
        
        Args:
            audio_data: Audio file bytes
            extension: File extension
        
        Returns:
            Path to saved file
        """
        audio_filename = f"upload_{uuid.uuid4().hex}{extension}"
        audio_path = os.path.join(self.audio_temp_dir, audio_filename)
        
        with open(audio_path, 'wb') as f:
            f.write(audio_data)
        
        logger.info(f"Saved uploaded audio to: {audio_path}")
        return audio_path

# Global instance
voice_service = VoiceService()
