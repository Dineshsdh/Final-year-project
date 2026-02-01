import os
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Application configuration settings"""
    
    # Base paths
    BASE_DIR: str = os.path.dirname(__file__)
    DATA_DIR: str = os.path.join(BASE_DIR, "data")
    UPLOAD_DIR: str = os.path.join(DATA_DIR, "uploads")
    DB_PATH: str = os.path.join(DATA_DIR, "fusionseek.db")
    VECTOR_STORE_PATH: str = os.path.join(DATA_DIR, "vector_store")
    AUDIO_TEMP_DIR: str = os.path.join(DATA_DIR, "audio_temp")
    
    # Ollama settings
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3:latest"
    OLLAMA_TIMEOUT: int = 120  # Increased timeout for complex queries
    
    # Embedding model settings (Nomic via Ollama)
    EMBEDDING_MODEL: str = "nomic-embed-text"
    EMBEDDING_DIMENSION: int = 768  # Nomic embed dimension
    CHUNK_SIZE: int = 800  # Larger chunks for better context
    CHUNK_OVERLAP: int = 150  # More overlap to preserve context
    
    # Vector search settings
    TOP_K_RESULTS: int = 7  # More results for comprehensive answers
    SIMILARITY_THRESHOLD: float = 0.35  # Higher threshold for more relevant results
    
    # LLM generation settings
    LLM_TEMPERATURE: float = 0.3  # Lower temperature for factual responses
    LLM_CONTEXT_WINDOW: int = 4096  # Larger context window
    LLM_MAX_TOKENS: int = 1024  # Allow longer responses
    
    # Voice settings
    WHISPER_MODEL: str = "base"  # Options: tiny, base, small, medium, large
    TTS_MODEL: str = "tts_models/en/ljspeech/tacotron2-DDC"
    
    # API settings
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100 MB
    ALLOWED_EXTENSIONS: set = {".pdf", ".docx", ".doc", ".txt", ".png", ".jpg", ".jpeg"}
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()

def ensure_directories():
    """Create necessary directories if they don't exist"""
    directories = [
        settings.DATA_DIR,
        settings.UPLOAD_DIR,
        settings.VECTOR_STORE_PATH,
        settings.AUDIO_TEMP_DIR
    ]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
