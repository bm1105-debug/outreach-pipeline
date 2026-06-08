import os
import logging
import requests

from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception


# Load .env file into os.environ at import time.
# If .env doesn't exist, this is a silent no-op — validate_env() catches that.

load_dotenv()

# Costants

REQUIRED_KEYS = [
    "OCEAN_API_KEY",
    "PROSPEO_API_KEY",
    "EAZYREACH_API_KEY",
    "BREVO_API_KEY",
]

# Environment Validation

def validate_env():
    """Fail fast if any required API key is missing or empty."""
    missing = [key for key in REQUIRED_KEYS if not os.getenv(key, "").strip()]
    
    if missing:
        print(f"[ERROR] Missing required environment variables: {', '.join(missing)}")
        print("        Copy .env.example to .env and fill in your API keys.")
        raise SystemExit(1)

# Logging

def get_logger(name: str) -> logging.Logger:
    """Return a named logger with a consistent format."""
    logger = logging.getLogger(name)

    # Only add the handler the first time - prevents duplicate log lines
    # if get_logger() is called more than once for the same name.
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(
            "%(asctime)s %(name)-12s %(levelname)-8s %(message)s", datefmt = "%H:%M:%S",
        ))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    
    return logger

# Retry Logic

def _is_retryable(exc: BaseException) -> bool:
    """Return True only for the transient HTTP errors (429, 5xx)."""
    if isinstance(exc, requests.HTTPError):
        return exc.response is not None and exc.response.status_code in {429, 500, 502, 503, 504}

    if isinstance(exc, (requests.ConnectionError, requests.Timeout)):
        return True
    return False


# Decorator: retry up to 4 times, doubling the wait each time (2s → 4s → 8s → 16s).
# Only retries on transient errors — not on 400 Bad Request or 401 Unauthorized.

retryable = retry(
    retry=retry_if_exception(_is_retryable),
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=2, min=2, max=16),
    reraise=True,  # if all attempts fail, raise the original exception
)