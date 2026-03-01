"""Request and response schemas for the TTS API."""

from typing import Optional, Literal, List
from pydantic import BaseModel, Field, field_validator


class TTSRequest(BaseModel):
    """Request model for TTS generation."""

    prompt: str = Field(
        ...,
        description="Text to synthesize (supports multi-lingual text)",
        min_length=1,
        max_length=2000
    )
    description: str = Field(
        ...,
        description="Natural language description of desired voice characteristics",
        min_length=10,
        max_length=500
    )
    output_format: Literal["wav", "mp3", "ogg"] = Field(
        default="wav",
        description="Audio output format"
    )
    filename: Optional[str] = Field(
        default=None,
        description="Optional custom filename (without extension)"
    )

    @field_validator("prompt")
    @classmethod
    def validate_prompt(cls, v: str) -> str:
        """Validate and clean prompt text."""
        v = v.strip()
        if not v:
            raise ValueError("Prompt cannot be empty or whitespace only")
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str) -> str:
        """Validate and clean description text."""
        v = v.strip()
        if not v:
            raise ValueError("Description cannot be empty or whitespace only")
        return v

    @field_validator("filename")
    @classmethod
    def validate_filename(cls, v: Optional[str]) -> Optional[str]:
        """Validate filename to prevent path traversal."""
        if v is None:
            return v
        # Remove any path separators and dangerous characters
        v = v.replace("/", "_").replace("\\", "_").replace("..", "_")
        v = "".join(c for c in v if c.isalnum() or c in ("-", "_"))
        return v if v else None


class TTSResponse(BaseModel):
    """Response model for TTS generation."""

    success: bool = Field(...,
                          description="Whether the generation was successful")
    message: str = Field(..., description="Status message")
    filename: Optional[str] = Field(
        None, description="Generated audio filename")
    file_path: Optional[str] = Field(
        None, description="Full path to generated file")
    download_url: Optional[str] = Field(
        None, description="URL to download the generated audio file")
    duration_seconds: Optional[float] = Field(
        None, description="Audio duration in seconds")
    generation_time_seconds: Optional[float] = Field(
        None,
        description="Time taken to generate audio"
    )


class HealthResponse(BaseModel):
    """Health check response."""

    model_config = {"protected_namespaces": ()}

    status: str = Field(..., description="Service status")
    model_loaded: bool = Field(..., description="Whether model is loaded")
    device: str = Field(..., description="Current device (cuda/mps/cpu)")


class InfoResponse(BaseModel):
    """Service information response."""

    model_config = {"protected_namespaces": ()}

    service_name: str = Field(..., description="Service name")
    version: str = Field(..., description="API version")
    model_name: str = Field(..., description="Model name or path")
    device: str = Field(..., description="Current device")
    device_name: Optional[str] = Field(None, description="Device name/model")
    max_concurrent_requests: int = Field(...,
                                         description="Max concurrent requests")
    supported_formats: list[str] = Field(...,
                                         description="Supported audio formats")
    model_configuration: dict = Field(
        default_factory=dict, description="Model configuration")


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[dict] = Field(
        None, description="Additional error details")


class FileItem(BaseModel):
    """Metadata for a single generated audio file."""

    filename: str = Field(..., description="Audio filename")
    size_bytes: int = Field(..., description="File size in bytes")
    created_at: float = Field(...,
                              description="Creation timestamp (Unix epoch)")
    download_url: str = Field(..., description="URL to download the file")


class FileListResponse(BaseModel):
    """Response model listing generated audio files."""

    files: List[FileItem] = Field(...,
                                  description="List of generated audio files")
    total: int = Field(..., description="Total number of files")
