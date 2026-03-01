"""Configuration management for Parler TTS API service."""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Configuration
    api_host: str = Field(default="0.0.0.0", description="API host address")
    api_port: int = Field(default=8000, description="API port")
    api_workers: int = Field(default=1, description="Number of API workers")

    # Model Configuration
    model_local_path: str = Field(
        default="/config/models/indic-parler-tts",
        description="Local path to the model"
    )
    model_hf_path: str = Field(
        default="ai4bharat/indic-parler-tts",
        description="HuggingFace model path as fallback"
    )

    # Device Configuration
    device: Optional[str] = Field(
        default=None,
        description="Force specific device (cuda, mps, cpu). Auto-detect if None"
    )

    # Request Handling
    max_concurrent_requests: int = Field(
        default=4,
        description="Maximum number of concurrent inference requests"
    )
    max_prompt_length: int = Field(
        default=2000,
        description="Maximum length of text prompt in characters"
    )
    max_description_length: int = Field(
        default=500,
        description="Maximum length of voice description in characters"
    )
    request_timeout: int = Field(
        default=300,
        description="Request timeout in seconds"
    )

    # Output Configuration
    data_dir: str = Field(
        default="/data",
        description="Directory for output audio files"
    )
    default_output_format: str = Field(
        default="wav",
        description="Default audio output format"
    )
    sampling_rate: int = Field(
        default=24000,
        description="Audio sampling rate (overridden by model config)"
    )

    # Logging
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR)"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        protected_namespaces = ()  # Allow model_ prefix in field names


# Global settings instance
settings = Settings()
