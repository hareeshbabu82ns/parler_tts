"""Model manager for thread-safe model loading and inference."""

import os
import logging
from typing import Optional, Tuple
import torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer
import numpy as np
from threading import Lock

from app.config import settings

logger = logging.getLogger(__name__)


class ModelManager:
    """Singleton class for managing TTS model lifecycle."""

    _instance = None
    _lock = Lock()

    def __new__(cls):
        """Ensure singleton pattern."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        """Initialize model manager (only once)."""
        if self._initialized:
            return

        self.model = None
        self.tokenizer = None
        self.description_tokenizer = None
        self.device = None
        self.model_path = None
        self.is_local_model = False
        self._inference_lock = Lock()
        self._initialized = True

        logger.info("ModelManager initialized")

    def _detect_device(self) -> str:
        """Detect the best available device (CUDA -> MPS -> CPU)."""
        if settings.device:
            device = settings.device.lower()
            logger.info(f"Using forced device: {device}")
            return device

        if torch.cuda.is_available():
            device = "cuda:0"
            logger.info(f"CUDA available: {torch.cuda.get_device_name(0)}")
        elif torch.backends.mps.is_available():
            device = "mps"
            logger.info("MPS (Apple Silicon) available")
        else:
            device = "cpu"
            logger.info("Using CPU (no GPU acceleration)")

        return device

    def _get_model_path(self) -> Tuple[str, bool]:
        """Determine model path (local or HuggingFace)."""
        local_path = settings.model_local_path
        hf_path = settings.model_hf_path

        if os.path.exists(local_path):
            logger.info(f"Found local model at: {local_path}")
            return local_path, True
        else:
            logger.info(
                f"Local model not found, will use HuggingFace: {hf_path}")
            return hf_path, False

    def load_model(self) -> bool:
        """Load the TTS model and tokenizers."""
        try:
            logger.info("Starting model loading...")

            # Detect device
            self.device = self._detect_device()

            # Get model path
            self.model_path, self.is_local_model = self._get_model_path()

            # Load model
            logger.info(f"Loading model from: {self.model_path}")
            self.model = ParlerTTSForConditionalGeneration.from_pretrained(
                self.model_path
            ).to(self.device)
            self.model.eval()  # Set to evaluation mode
            logger.info("Model loaded successfully")

            # Load tokenizer
            logger.info("Loading tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            logger.info("Tokenizer loaded successfully")

            # Load description tokenizer
            logger.info("Loading description tokenizer...")
            self.description_tokenizer = AutoTokenizer.from_pretrained(
                self.model.config.text_encoder._name_or_path
            )
            logger.info("Description tokenizer loaded successfully")

            logger.info(f"Model setup complete on device: {self.device}")
            return True

        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}", exc_info=True)
            return False

    def generate_audio(
        self,
        prompt: str,
        description: str
    ) -> Tuple[Optional[np.ndarray], Optional[int], Optional[str]]:
        """
        Generate audio from text prompt and voice description.

        Args:
            prompt: Text to synthesize
            description: Voice characteristics description

        Returns:
            Tuple of (audio_array, sampling_rate, error_message)
        """
        if not self.is_loaded():
            return None, None, "Model not loaded"

        try:
            # Thread-safe inference
            with self._inference_lock:
                # Tokenize inputs
                description_inputs = self.description_tokenizer(
                    description,
                    return_tensors="pt"
                ).to(self.device)

                prompt_inputs = self.tokenizer(
                    prompt,
                    return_tensors="pt"
                ).to(self.device)

                # Generate audio
                with torch.no_grad():
                    generation = self.model.generate(
                        input_ids=description_inputs.input_ids,
                        attention_mask=description_inputs.attention_mask,
                        prompt_input_ids=prompt_inputs.input_ids,
                        prompt_attention_mask=prompt_inputs.attention_mask
                    )

                # Convert to numpy array
                audio_array = generation.cpu().numpy().squeeze()
                sampling_rate = self.model.config.sampling_rate

                return audio_array, sampling_rate, None

        except torch.cuda.OutOfMemoryError:
            error_msg = "GPU out of memory. Try reducing prompt length or using CPU."
            logger.error(error_msg)
            return None, None, error_msg
        except Exception as e:
            error_msg = f"Generation failed: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return None, None, error_msg

    def is_loaded(self) -> bool:
        """Check if model is loaded and ready."""
        return (
            self.model is not None
            and self.tokenizer is not None
            and self.description_tokenizer is not None
        )

    def get_device_info(self) -> dict:
        """Get device information."""
        info = {"device": str(self.device)}

        if self.device and "cuda" in str(self.device):
            if torch.cuda.is_available():
                info["device_name"] = torch.cuda.get_device_name(0)
                info["cuda_version"] = torch.version.cuda
        elif self.device == "mps":
            info["device_name"] = "Apple Silicon (MPS)"
        else:
            info["device_name"] = "CPU"

        return info

    def get_model_config(self) -> dict:
        """Get model configuration details."""
        if not self.is_loaded():
            return {}

        return {
            "model_path": self.model_path,
            "is_local": self.is_local_model,
            "sampling_rate": self.model.config.sampling_rate,
            "device": str(self.device)
        }


# Global model manager instance
model_manager = ModelManager()
