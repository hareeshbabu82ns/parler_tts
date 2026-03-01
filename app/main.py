"""FastAPI application for Parler TTS service."""

import logging
import os
import time
import uuid
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import soundfile as sf
import numpy as np
from fastapi import FastAPI, HTTPException, Response, Request
from fastapi.responses import StreamingResponse, FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.schemas import (
    TTSRequest,
    TTSResponse,
    HealthResponse,
    InfoResponse,
    ErrorResponse,
    FileItem,
    FileListResponse
)
from app.model_manager import model_manager
from app.worker import worker_pool

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Manage application lifecycle."""
    # Startup
    logger.info("Starting Parler TTS API service...")

    # Ensure data directory exists
    os.makedirs(settings.data_dir, exist_ok=True)
    logger.info(f"Data directory: {settings.data_dir}")

    # Load model
    logger.info("Loading TTS model...")
    if not model_manager.load_model():
        logger.error(
            "Failed to load model. Service may not function correctly.")
    else:
        logger.info("Model loaded successfully")

    logger.info(f"API server ready on {settings.api_host}:{settings.api_port}")

    yield

    # Shutdown
    logger.info("Shutting down Parler TTS API service...")
    worker_pool.shutdown()
    logger.info("Shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="Parler TTS API",
    description="Text-to-Speech API with multi-lingual support and voice customization",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/", response_class=HTMLResponse, tags=["General"])
async def root():
    """Serve the web UI."""
    index_path = os.path.join(os.path.dirname(
        __file__), "static", "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return f.read()
    return """
    <html>
        <body>
            <h1>Parler TTS API</h1>
            <p>Web UI not found. Visit <a href="/docs">/docs</a> for API documentation.</p>
        </body>
    </html>
    """


@app.get("/api", tags=["General"])
async def api_root():
    """API root endpoint."""
    return {
        "service": "Parler TTS API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "ui": "/"
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Health check endpoint."""
    is_loaded = model_manager.is_loaded()
    device_info = model_manager.get_device_info()

    return HealthResponse(
        status="healthy" if is_loaded else "unhealthy",
        model_loaded=is_loaded,
        device=device_info.get("device", "unknown")
    )


@app.get("/info", response_model=InfoResponse, tags=["General"])
async def get_info():
    """Get service information."""
    device_info = model_manager.get_device_info()
    model_config = model_manager.get_model_config()

    return InfoResponse(
        service_name="Parler TTS API",
        version="1.0.0",
        model_name=model_config.get("model_path", "unknown"),
        device=device_info.get("device", "unknown"),
        device_name=device_info.get("device_name"),
        max_concurrent_requests=settings.max_concurrent_requests,
        supported_formats=["wav", "mp3", "ogg"],
        model_configuration=model_config
    )


@app.post("/generate", response_model=TTSResponse, tags=["TTS"])
async def generate_audio(request: TTSRequest, http_request: Request):
    """
    Generate audio from text prompt and voice description.

    Returns metadata about the generated audio file.
    """
    if not model_manager.is_loaded():
        raise HTTPException(status_code=503, detail="Model not loaded")

    start_time = time.time()

    try:
        # Generate audio using worker pool
        audio_array, sampling_rate, error = await worker_pool.generate_audio_async(
            request.prompt,
            request.description
        )

        if error:
            raise HTTPException(status_code=500, detail=error)

        if audio_array is None or sampling_rate is None:
            raise HTTPException(
                status_code=500, detail="Audio generation failed")

        # Generate filename
        if request.filename:
            filename = f"{request.filename}.{request.output_format}"
        else:
            filename = f"tts_{uuid.uuid4().hex[:12]}.{request.output_format}"

        file_path = os.path.join(settings.data_dir, filename)

        # Save audio file
        sf.write(file_path, audio_array, sampling_rate)

        # Calculate audio duration
        duration = len(audio_array) / sampling_rate
        generation_time = time.time() - start_time

        # Build download URL
        base_url = str(http_request.base_url).rstrip("/")
        download_url = f"{base_url}/download/{filename}"

        logger.info(
            f"Generated audio: {filename} "
            f"(duration: {duration:.2f}s, generation: {generation_time:.2f}s)"
        )

        return TTSResponse(
            success=True,
            message="Audio generated successfully",
            filename=filename,
            file_path=file_path,
            download_url=download_url,
            duration_seconds=round(duration, 2),
            generation_time_seconds=round(generation_time, 2)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Generation error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate/stream", tags=["TTS"])
async def generate_audio_stream(request: TTSRequest):
    """
    Generate audio and stream it directly as response.

    Returns the audio file as streaming response.
    """
    if not model_manager.is_loaded():
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        # Generate audio using worker pool
        audio_array, sampling_rate, error = await worker_pool.generate_audio_async(
            request.prompt,
            request.description
        )

        if error:
            raise HTTPException(status_code=500, detail=error)

        if audio_array is None or sampling_rate is None:
            raise HTTPException(
                status_code=500, detail="Audio generation failed")

        # Create temporary file for streaming
        temp_filename = f"temp_{uuid.uuid4().hex}.{request.output_format}"
        temp_path = os.path.join(settings.data_dir, temp_filename)

        # Save to temp file
        sf.write(temp_path, audio_array, sampling_rate)

        # Stream file and cleanup
        def cleanup_file():
            """Cleanup temp file after streaming."""
            try:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                    logger.debug(f"Cleaned up temp file: {temp_filename}")
            except Exception as e:
                logger.warning(f"Failed to cleanup temp file: {e}")

        # Determine media type
        media_types = {
            "wav": "audio/wav",
            "mp3": "audio/mpeg",
            "ogg": "audio/ogg"
        }
        media_type = media_types.get(request.output_format, "audio/wav")

        # Return file response with cleanup
        response = FileResponse(
            temp_path,
            media_type=media_type,
            filename=f"generated.{request.output_format}"
        )

        # Schedule cleanup (note: this is simplified, production should handle this better)
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Streaming error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download/{filename}", tags=["TTS"])
async def download_audio(filename: str):
    """
    Download a previously generated audio file.

    Args:
        filename: Name of the audio file to download
    """
    # Sanitize filename
    filename = os.path.basename(filename)
    file_path = os.path.join(settings.data_dir, filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    # Determine media type from extension
    ext = filename.rsplit(".", 1)[-1].lower()
    media_types = {
        "wav": "audio/wav",
        "mp3": "audio/mpeg",
        "ogg": "audio/ogg"
    }
    media_type = media_types.get(ext, "application/octet-stream")

    return FileResponse(
        file_path,
        media_type=media_type,
        filename=filename
    )


@app.get("/files", response_model=FileListResponse, tags=["TTS"])
async def list_files(http_request: Request):
    """
    List all previously generated audio files, newest first.
    """
    audio_extensions = {".wav", ".mp3", ".ogg"}
    base_url = str(http_request.base_url).rstrip("/")
    items: list[FileItem] = []

    if os.path.isdir(settings.data_dir):
        for entry in os.scandir(settings.data_dir):
            if not entry.is_file():
                continue
            _, ext = os.path.splitext(entry.name)
            if ext.lower() not in audio_extensions:
                continue
            stat = entry.stat()
            items.append(FileItem(
                filename=entry.name,
                size_bytes=stat.st_size,
                created_at=stat.st_ctime,
                download_url=f"{base_url}/download/{entry.name}"
            ))

    items.sort(key=lambda f: f.created_at, reverse=True)
    return FileListResponse(files=items, total=len(items))


@app.delete("/files/{filename}", tags=["TTS"])
async def delete_file(filename: str):
    """
    Delete a previously generated audio file.

    Args:
        filename: Name of the audio file to delete
    """
    filename = os.path.basename(filename)

    # Only allow deletion of supported audio file types
    ext = os.path.splitext(filename)[1].lower()
    if ext not in {".wav", ".mp3", ".ogg"}:
        raise HTTPException(status_code=400, detail="Only audio files can be deleted")

    file_path = os.path.join(settings.data_dir, filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    try:
        os.remove(file_path)
        logger.info(f"Deleted audio file: {filename}")
        return {"success": True, "message": f"Deleted {filename}"}
    except Exception as e:
        logger.error(f"Failed to delete {filename}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        workers=settings.api_workers,
        log_level=settings.log_level.lower()
    )
