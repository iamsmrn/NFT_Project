import time
import threading
from utils.logger import get_logger

logger = get_logger(__name__)


class RateLimiter:
    """
    Simple token-bucket rate limiter for API calls.
    Thread-safe. Useful when bulk-fetching NFTs.

    Usage:
        limiter = RateLimiter(calls_per_second=2)
        limiter.wait()   # call before each API request
    """

    def __init__(self, calls_per_second: float = 2.0):
        self._min_interval = 1.0 / calls_per_second
        self._last_call_time = 0.0
        self._lock = threading.Lock()

    def wait(self) -> None:
        """Block until it is safe to make the next API call."""
        with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_call_time
            sleep_for = self._min_interval - elapsed
            if sleep_for > 0:
                logger.debug(f"[RateLimiter] Sleeping {sleep_for:.3f}s")
                time.sleep(sleep_for)
            self._last_call_time = time.monotonic()
