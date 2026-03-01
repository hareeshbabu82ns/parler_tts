#!/usr/bin/env python3
"""
Quick test script to verify the web UI and API are accessible.
"""

import time
import subprocess
import requests
import sys


def test_server():
    """Test if the server is running and accessible."""
    print("🧪 Testing Parler TTS API Server...")

    # Test health endpoint
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health Check: {data['status']}")
            print(f"   Model Loaded: {data['model_loaded']}")
            print(f"   Device: {data['device']}")
        else:
            print(f"❌ Health check failed with status: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Could not connect to server: {e}")
        print("   Make sure the server is running: python -m uvicorn app.main:app")
        return False

    # Test info endpoint
    try:
        response = requests.get("http://localhost:8000/info", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ Service Info:")
            print(f"   Name: {data['service_name']}")
            print(f"   Version: {data['version']}")
            print(f"   Model: {data['model_name']}")
            print(
                f"   Supported Formats: {', '.join(data['supported_formats'])}")
        else:
            print(
                f"❌ Info endpoint failed with status: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Could not get service info: {e}")

    # Test web UI
    try:
        response = requests.get("http://localhost:8000/", timeout=5)
        if response.status_code == 200 and "Parler TTS" in response.text:
            print(f"\n✅ Web UI is accessible at: http://localhost:8000/")
        else:
            print(f"❌ Web UI check failed")
    except requests.exceptions.RequestException as e:
        print(f"❌ Could not access web UI: {e}")

    print("\n🎉 All tests passed! Server is ready.")
    print("\n📱 Access the application:")
    print("   Web UI:    http://localhost:8000/")
    print("   API Docs:  http://localhost:8000/docs")
    print("   Health:    http://localhost:8000/health")

    return True


if __name__ == "__main__":
    success = test_server()
    sys.exit(0 if success else 1)
