# Multi-stage Dockerfile for Parler TTS API
# Optimized for CUDA, MPS, and CPU deployment

# Stage 1: Base image with PyTorch
FROM pytorch/pytorch:2.1.2-cuda12.1-cudnn8-runtime AS base

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
  libsndfile1 \
  ffmpeg \
  git \
  && rm -rf /var/lib/apt/lists/*

# Stage 2: Dependencies
FROM base AS dependencies

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Stage 3: Application
FROM dependencies AS application

# Copy application code
COPY app/ ./app/

# Create directories for data and models
RUN mkdir -p /data /config/models

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV DATA_DIR=/data
ENV MODEL_LOCAL_PATH=/config/models/indic-parler-tts

# Expose API port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Run the application
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
