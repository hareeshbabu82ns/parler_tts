# Parler TTS API

A production-ready FastAPI service for text-to-speech generation using Parler TTS with multi-lingual support, voice customization, and automatic device detection (CUDA → MPS → CPU).

> **🚀 New to this project?** Check out the [Quick Start Guide](QUICKSTART.md) for a fast introduction!

## Features

- 🎙️ **Multi-lingual Support**: Supports Telugu, Sanskrit, Hindi, English and mixed-language text
- 🎨 **Voice Customization**: Natural language description of voice characteristics
- ⚡ **Automatic Device Detection**: CUDA GPU → Apple MPS → CPU fallback
- 🔄 **Concurrent Requests**: Thread pool for handling multiple requests
- 📡 **Streaming API**: Direct audio streaming or file download
- 🐳 **Docker Ready**: Complete containerization with volume mounts
- 🔧 **Configurable**: Environment-based configuration
- 📊 **Health Monitoring**: Health check and info endpoints
- 🚀 **CI/CD Ready**: GitHub Actions for automated Docker builds

## Quick Start

### Local Development

1. **Install dependencies**:

```bash
pip install -r requirements.txt
```

2. **Set up environment** (optional):

```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Run the server**:

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

4. **Access the application**:

- **Web UI**: http://localhost:8000/ (Interactive interface)
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Docker Deployment

1. **Build and run with Docker Compose**:

```bash
docker-compose up -d
```

2. **Or build manually**:

```bash
docker build -t parler-tts-api .
docker run -p 8000:8000 -v ./data:/data -v ./config:/config parler-tts-api
```

3. **For NVIDIA GPU support**, uncomment the GPU section in `docker-compose.yml`:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
```

## Web UI

The service includes an interactive web interface for easy testing and usage.

### Features

- 🎨 **Beautiful Interface**: Modern, gradient-based design
- 📝 **Example Prompts**: Pre-loaded examples for quick testing
- 🎵 **Generate & Download**: Create and save audio files
- 📡 **Stream Audio**: Real-time audio playback
- 📂 **File Management**: View and manage generated files
- 💚 **Health Check**: Monitor service status
- 📊 **Statistics**: View generation time and audio duration

### Usage

1. Open http://localhost:8000/ in your browser
2. Enter text in the "Text to Synthesize" field (supports multi-lingual)
3. Customize voice description (or use the default)
4. Choose output format (WAV, MP3, or OGG)
5. Click "Generate & Download" or "Stream Audio"
6. Play or download generated audio files

### Screenshots

The UI provides:

- Multi-lingual text input with example prompts
- Voice characteristic customization
- Real-time audio generation with progress indicators
- Inline audio player for immediate playback
- File history with download and play options
- Service health monitoring

## API Endpoints

### Generate Audio (Download)

```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "తపఃస్వాధ్యాయనిరతం తపస్వీ వాగ్విదాం వరమ్",
    "description": "A female speaker with a slightly expressive and animated speech with a slow speed and pitch. The recording is of very high quality.",
    "output_format": "wav"
  }'
```

Response:

```json
{
  "success": true,
  "message": "Audio generated successfully",
  "filename": "tts_abc123def456.wav",
  "file_path": "/data/tts_abc123def456.wav",
  "duration_seconds": 5.23,
  "generation_time_seconds": 2.15
}
```

### Generate Audio (Stream)

```bash
curl -X POST "http://localhost:8000/generate/stream" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Hello world",
    "description": "A male speaker with clear speech",
    "output_format": "wav"
  }' \
  --output audio.wav
```

### Health Check

```bash
curl http://localhost:8000/health
```

Response:

```json
{
  "status": "healthy",
  "model_loaded": true,
  "device": "cuda:0"
}
```

### Service Info

```bash
curl http://localhost:8000/info
```

Response:

```json
{
  "service_name": "Parler TTS API",
  "version": "1.0.0",
  "model_name": "ai4bharat/indic-parler-tts",
  "device": "cuda:0",
  "device_name": "NVIDIA GeForce RTX 3090",
  "max_concurrent_requests": 4,
  "supported_formats": ["wav", "mp3", "ogg"],
  "model_configuration": {
    "model_path": "/config/models/indic-parler-tts",
    "is_local": true,
    "sampling_rate": 24000
  }
}
```

### Download Generated File

```bash
curl http://localhost:8000/download/tts_abc123def456.wav --output downloaded.wav
```

## Configuration

### Environment Variables

| Variable                  | Default                           | Description                           |
| ------------------------- | --------------------------------- | ------------------------------------- |
| `API_HOST`                | `0.0.0.0`                         | API host address                      |
| `API_PORT`                | `8000`                            | API port                              |
| `API_WORKERS`             | `1`                               | Number of API workers                 |
| `MODEL_LOCAL_PATH`        | `/config/models/indic-parler-tts` | Local model path                      |
| `MODEL_HF_PATH`           | `ai4bharat/indic-parler-tts`      | HuggingFace model fallback            |
| `DEVICE`                  | `None` (auto-detect)              | Force device: `cuda`, `mps`, or `cpu` |
| `MAX_CONCURRENT_REQUESTS` | `4`                               | Max concurrent inference requests     |
| `MAX_PROMPT_LENGTH`       | `2000`                            | Max prompt length (characters)        |
| `MAX_DESCRIPTION_LENGTH`  | `500`                             | Max description length (characters)   |
| `REQUEST_TIMEOUT`         | `300`                             | Request timeout (seconds)             |
| `DATA_DIR`                | `/data`                           | Output directory for audio files      |
| `DEFAULT_OUTPUT_FORMAT`   | `wav`                             | Default audio format                  |
| `LOG_LEVEL`               | `INFO`                            | Logging level                         |

### Voice Description Examples

```python
# Female, expressive, slow
"A female speaker with a slightly expressive and animated speech with a slow speed and pitch. The recording is of very high quality."

# Male, clear, normal
"A male speaker with clear and precise speech at normal speed. High quality recording with minimal background noise."

# Female, fast, energetic
"A young female voice speaking quickly with high energy and enthusiasm. Studio quality recording."

# Male, deep, calm
"A mature male voice with deep tone speaking slowly and calmly. Professional broadcast quality."
```

## Directory Structure

```
parler_tts/
├── app/
│   ├── __init__.py
│   ├── config.py           # Configuration management
│   ├── schemas.py          # Request/response models
│   ├── model_manager.py    # Model loading & inference
│   ├── worker.py           # Thread pool for concurrency
│   ├── main.py             # FastAPI application
│   └── static/
│       └── index.html      # Web UI
├── data/                   # Output audio files (mounted volume)
├── config/                 # Model storage (mounted volume)
│   └── models/
│       └── indic-parler-tts/
├── .github/
│   └── workflows/
│       └── docker-publish.yml  # CI/CD workflow
├── test.py                 # Original test script
├── requirements.txt        # Python dependencies
├── Dockerfile              # Container image definition
├── docker-compose.yml      # Docker orchestration
├── .env.example            # Example environment file
└── README.md               # This file
```

## Python Client Example

```python
import requests

# API endpoint
url = "http://localhost:8000/generate"

# Request payload
payload = {
    "prompt": "తపఃస్వాధ్యాయనిరతం తపస్వీ వాగ్విదాం వరమ్",
    "description": "A female speaker with expressive speech",
    "output_format": "wav",
    "filename": "my_audio"  # Optional custom filename
}

# Generate audio
response = requests.post(url, json=payload)
result = response.json()

if result["success"]:
    print(f"Audio generated: {result['filename']}")
    print(f"Duration: {result['duration_seconds']}s")

    # Download the file
    download_url = f"http://localhost:8000/download/{result['filename']}"
    audio_data = requests.get(download_url)

    with open(result['filename'], 'wb') as f:
        f.write(audio_data.content)
else:
    print(f"Error: {result['message']}")
```

## GitHub Actions CI/CD

The repository includes automated Docker image building and publishing to GitHub Container Registry.

### Setup

1. **Enable GitHub Container Registry** in your repository settings
2. **Push to main branch** or create a tag to trigger build:

```bash
git tag v1.0.0
git push origin v1.0.0
```

3. **Pull the image**:

```bash
docker pull ghcr.io/your-username/parler_tts:latest
```

### Workflow Triggers

- **Push to `main`**: Builds and pushes `latest` tag
- **Push to `develop`**: Builds and pushes `develop` tag
- **Tag `v*.*.*`**: Builds and pushes version tags (e.g., `v1.0.0`, `1.0`, `1`)
- **Pull requests**: Builds only (no push)
- **Manual trigger**: Via GitHub Actions UI

## Device Support

### NVIDIA GPU (CUDA)

- Automatically detected if CUDA is available
- Best performance for inference
- Requires NVIDIA GPU with CUDA 11.8+

### Apple Silicon (MPS)

- Automatically detected on Mac with M1/M2/M3 chips
- Good performance for development
- Requires macOS 12.3+

### CPU Fallback

- Works on any system
- Slower inference (5-10x slower than GPU)
- Suitable for low-volume usage

## Performance Considerations

- **First request**: Slower due to model loading (30-60 seconds)
- **Subsequent requests**: Fast inference (1-5 seconds per request)
- **Concurrent requests**: Handled via thread pool (default: 4 workers)
- **Memory usage**: ~2-4GB RAM + model size (~1-2GB)
- **GPU memory**: ~2-4GB VRAM for CUDA

## Troubleshooting

### Model not loading

```bash
# Check logs
docker-compose logs parler-tts-api

# Verify model path
ls -la ./config/models/indic-parler-tts
```

### CUDA out of memory

- Reduce `MAX_CONCURRENT_REQUESTS` to 1 or 2
- Use shorter prompts
- Fallback to CPU: `DEVICE=cpu`

### Port already in use

```bash
# Change port in docker-compose.yml or .env
API_PORT=8001
```

### Permission errors

```bash
# Fix data directory permissions
chmod -R 777 ./data
chmod -R 777 ./config
```

## Testing

### Quick Server Test

```bash
# Run the test script to verify everything is working
python test_server.py
```

This will check:

- Server connectivity
- Health endpoint
- Info endpoint
- Web UI accessibility

### Manual Testing via Web UI

1. Open http://localhost:8000/ in your browser
2. Try the example prompts by clicking on them
3. Click "Generate & Download" to create an audio file
4. Click "Stream Audio" for immediate playback
5. Use "Check Health" to verify model status

### API Testing with curl

```bash
# Health check
curl http://localhost:8000/health

# Generate audio
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Hello world",
    "description": "A clear female voice"
  }'
```

## License

This project uses the Parler TTS model from AI4Bharat. Please refer to the model's license for usage terms.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## Support

For issues and questions:

- Open an issue on GitHub
- Check API documentation: http://localhost:8000/docs
- Review logs: `docker-compose logs -f`

---

Built with ❤️ using FastAPI and Parler TTS
