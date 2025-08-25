"""Configuration settings for the Tutor Transcript Annotator."""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""
    
    # Ollama API
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2:latest")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./tutor_annotator.db")
    
    # Application
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # API Settings
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    
    # Streamlit Settings
    STREAMLIT_SERVER_PORT: int = int(os.getenv("STREAMLIT_SERVER_PORT", "8501"))
    STREAMLIT_SERVER_ADDRESS: str = os.getenv("STREAMLIT_SERVER_ADDRESS", "0.0.0.0")
    
    # Annotation Settings
    MAX_BATCH_SIZE: int = 20  # Maximum utterances per Ollama API call
    MAX_RETRIES: int = 3  # Maximum retries for API calls
    TEMPERATURE: float = 0.2  # Ollama temperature for consistent output
    
    # Valid annotation labels
    VALID_LABELS = {
        "HINT",
        "PROMPT", 
        "EXPLAIN",
        "CHECK_FOR_UNDERSTANDING",
        "FEEDBACK_POSITIVE",
        "FEEDBACK_CORRECTIVE",
        "METACOGNITIVE_PROMPT",
        "QUESTION_SCAFFOLDING",
        "ERROR_DIAGNOSIS"
    }
    
    @classmethod
    def validate(cls) -> None:
        """Validate required settings."""
        # For Ollama, we just need to ensure the base URL is set
        if not cls.OLLAMA_BASE_URL:
            raise ValueError("OLLAMA_BASE_URL environment variable is required")


# Global settings instance
settings = Settings()
