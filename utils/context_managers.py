"""
Context managers for resource management.
"""

import time
from contextlib import contextmanager
from typing import Generator, Any
import requests
from PyQt6.QtCore import QThread

from core.exceptions import ScrapingError, RateLimitError


@contextmanager
def managed_session() -> Generator[requests.Session, None, None]:
    """Properly manages HTTP session lifecycle."""
    session = requests.Session()
    try:
        yield session
    finally:
        session.close()


@contextmanager
def managed_worker(worker: QThread) -> Generator[QThread, None, None]:
    """Properly manages thread lifecycle."""
    try:
        yield worker
    finally:
        if worker.isRunning():
            worker.quit()
            worker.wait(timeout=5000)  # Wait up to 5 seconds


@contextmanager
def rate_limited_request(delay: float = 2.0, jitter: float = 1.0) -> Generator[None, None, None]:
    """Context manager for rate limiting requests."""
    # Add jitter to avoid synchronized requests
    import random
    actual_delay = delay + random.uniform(0, jitter)
    time.sleep(actual_delay)
    try:
        yield
    finally:
        pass


@contextmanager
def retry_on_failure(max_retries: int = 3, backoff_factor: float = 2.0) -> Generator[None, None, None]:
    """Context manager for retrying operations with exponential backoff."""
    for attempt in range(max_retries + 1):
        try:
            yield
            break
        except Exception as e:
            if attempt == max_retries:
                raise
            wait_time = backoff_factor ** attempt
            time.sleep(wait_time)


@contextmanager
def handle_scraping_errors(url: str = None, source: str = None) -> Generator[None, None, None]:
    """Context manager for handling scraping-specific errors."""
    try:
        yield
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            raise RateLimitError(
                f"Rate limit exceeded for {source or 'unknown source'}",
                url=url,
                status_code=429,
                source=source,
                retry_after=int(e.response.headers.get('Retry-After', 5))
            )
        else:
            raise ScrapingError(
                f"HTTP error {e.response.status_code} for {source or 'unknown source'}",
                url=url,
                status_code=e.response.status_code,
                source=source
            )
    except requests.exceptions.Timeout:
        raise ScrapingError(
            f"Request timeout for {source or 'unknown source'}",
            url=url,
            source=source
        )
    except requests.exceptions.ConnectionError:
        raise ScrapingError(
            f"Connection error for {source or 'unknown source'}",
            url=url,
            source=source
        )
    except Exception as e:
        raise ScrapingError(
            f"Unexpected error for {source or 'unknown source'}: {str(e)}",
            url=url,
            source=source
        )
