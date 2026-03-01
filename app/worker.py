"""Worker pool for managing concurrent TTS requests."""

import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import Optional, Tuple
import numpy as np

from app.config import settings
from app.model_manager import model_manager

logger = logging.getLogger(__name__)


class WorkerPool:
    """Thread pool for handling concurrent TTS generation requests."""

    def __init__(self, max_workers: Optional[int] = None):
        """Initialize worker pool."""
        self.max_workers = max_workers or settings.max_concurrent_requests
        self.executor = ThreadPoolExecutor(
            max_workers=self.max_workers,
            thread_name_prefix="tts_worker"
        )
        logger.info(f"WorkerPool initialized with {self.max_workers} workers")

    async def generate_audio_async(
        self,
        prompt: str,
        description: str
    ) -> Tuple[Optional[np.ndarray], Optional[int], Optional[str]]:
        """
        Generate audio asynchronously using thread pool.

        Args:
            prompt: Text to synthesize
            description: Voice characteristics description

        Returns:
            Tuple of (audio_array, sampling_rate, error_message)
        """
        loop = asyncio.get_event_loop()

        try:
            # Run blocking generation in thread pool
            result = await loop.run_in_executor(
                self.executor,
                model_manager.generate_audio,
                prompt,
                description
            )
            return result
        except Exception as e:
            error_msg = f"Worker pool error: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return None, None, error_msg

    def shutdown(self, wait: bool = True):
        """Shutdown the worker pool."""
        logger.info("Shutting down worker pool...")
        self.executor.shutdown(wait=wait)
        logger.info("Worker pool shutdown complete")


# Global worker pool instance
worker_pool = WorkerPool()
