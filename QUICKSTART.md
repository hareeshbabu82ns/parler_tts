# Quick Start Guide - Parler TTS API

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Start the Server

```bash
./start_server.sh
# or
python -m uvicorn app.main:app --reload
```

### Step 3: Open the Web UI

Open your browser to: **http://localhost:8000**

---

## 🎯 Using the Web UI

### Generate Audio (3 ways)

#### Option 1: Use Example Prompts

1. Click on any example prompt card
2. Click "Generate & Download" or "Stream Audio"

#### Option 2: Custom Text

1. Enter your text in "Text to Synthesize"
2. Customize the voice description
3. Select output format (WAV, MP3, or OGG)
4. Click "Generate & Download" or "Stream Audio"

#### Option 3: Multi-lingual Text

Mix languages freely:

```
తపఃస్వాధ్యాయనిరతం (Telugu) + नमस्ते (Hindi) + Hello (English)
```

---

## 🎨 Voice Customization Examples

### Female Voices

```
A female speaker with expressive speech at slow speed. High quality recording.
A young female voice speaking quickly with enthusiasm.
A mature female speaker with calm, professional tone.
```

### Male Voices

```
A male speaker with clear and precise speech at normal speed.
A deep male voice speaking slowly and calmly.
A young male voice with energetic delivery.
```

### Characteristics You Can Specify

- **Gender**: Female, male, young, mature
- **Speed**: Slow, normal, fast
- **Tone**: Expressive, calm, energetic, professional
- **Quality**: High quality, studio quality, clear recording
- **Emotion**: Animated, enthusiastic, calm, serious

---

## 📊 Features Overview

| Feature                | Description                                  |
| ---------------------- | -------------------------------------------- |
| 🎵 Generate & Download | Creates audio file and downloads it          |
| 📡 Stream Audio        | Plays audio immediately in browser           |
| 💚 Check Health        | Verifies model and service status            |
| 📂 File History        | Shows all generated files with play/download |
| 📝 Examples            | Pre-loaded prompts for quick testing         |

---

## 🔧 Configuration

### Environment Variables (Optional)

Create a `.env` file to customize:

```bash
# Device selection (auto-detect by default)
DEVICE=cuda  # or mps, cpu

# Model path
MODEL_LOCAL_PATH=/config/models/indic-parler-tts

# Server settings
API_PORT=8000
MAX_CONCURRENT_REQUESTS=4
```

---

## 📱 API Access

### REST API

Swagger UI: http://localhost:8000/docs

### Python Client

```python
import requests

response = requests.post("http://localhost:8000/generate", json={
    "prompt": "Your text here",
    "description": "A clear female voice"
})
print(response.json())
```

### cURL

```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello", "description": "Clear voice"}'
```

---

## 🐳 Docker Quick Start

```bash
# Start with docker-compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

---

## 🎓 Tips & Tricks

1. **Better Quality**: Use detailed voice descriptions
2. **Faster Generation**: Use shorter text prompts
3. **Multi-lingual**: Mix languages freely in one prompt
4. **Streaming**: Use "Stream Audio" for immediate playback
5. **Download**: Use "Generate & Download" to save files

---

## ⚡ Performance

| Device    | First Request | Subsequent Requests |
| --------- | ------------- | ------------------- |
| CUDA GPU  | ~30-60s       | ~1-3s               |
| Apple MPS | ~40-90s       | ~2-5s               |
| CPU       | ~60-120s      | ~5-15s              |

_First request includes model loading time_

---

## 🆘 Troubleshooting

### Server won't start

```bash
# Check if port is in use
lsof -i :8000

# Use different port
API_PORT=8001 python -m uvicorn app.main:app
```

### Model not loading

```bash
# Check logs
tail -f logs/app.log

# Verify dependencies
python test_server.py
```

### Out of memory

- Reduce `MAX_CONCURRENT_REQUESTS` to 1
- Use CPU: `DEVICE=cpu`
- Close other applications

---

## 📚 More Information

- Full Documentation: [README.md](README.md)
- API Reference: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

---

**Need Help?** Open an issue on GitHub or check the logs!
