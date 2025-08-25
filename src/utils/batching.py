"""Batching utilities for processing utterances with retry logic."""

import asyncio
import random
import time
from typing import List, Callable, Any, TypeVar, Generic
import logging

logger = logging.getLogger(__name__)

T = TypeVar('T')
R = TypeVar('R')


def chunk_list(lst: List[T], chunk_size: int) -> List[List[T]]:
    """Split a list into chunks of specified size."""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def exponential_backoff_with_jitter(attempt: int, base_delay: float = 1.0, max_delay: float = 60.0) -> float:
    """Calculate delay with exponential backoff and jitter."""
    delay = min(base_delay * (2 ** attempt), max_delay)
    jitter = random.uniform(0, 0.1 * delay)
    return delay + jitter


def retry_with_backoff(
    func: Callable,
    *args,
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    **kwargs
) -> Any:
    """Retry a function with exponential backoff."""
    last_exception = None
    
    for attempt in range(max_retries + 1):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            last_exception = e
            if attempt == max_retries:
                logger.error(f"Max retries ({max_retries}) exceeded. Last error: {e}")
                raise
            
            delay = exponential_backoff_with_jitter(attempt, base_delay, max_delay)
            logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay:.2f}s...")
            time.sleep(delay)
    
    raise last_exception


def process_batch_with_retry(
    items: List[T],
    process_func: Callable[[List[T]], List[R]],
    batch_size: int = 20,
    max_retries: int = 3,
    base_delay: float = 1.0
) -> List[R]:
    """Process items in batches with retry logic."""
    results = []
    batches = chunk_list(items, batch_size)
    
    for i, batch in enumerate(batches):
        logger.info(f"Processing batch {i + 1}/{len(batches)} ({len(batch)} items)")
        
        try:
            batch_results = retry_with_backoff(
                process_func,
                batch,
                max_retries=max_retries,
                base_delay=base_delay
            )
            results.extend(batch_results)
        except Exception as e:
            logger.error(f"Failed to process batch {i + 1}: {e}")
            # Continue with next batch instead of failing completely
            continue
    
    return results


class RateLimiter:
    """Simple rate limiter for API calls."""
    
    def __init__(self, calls_per_second: float = 10.0):
        self.calls_per_second = calls_per_second
        self.min_interval = 1.0 / calls_per_second
        self.last_call_time = 0.0
    
    def wait_if_needed(self):
        """Wait if necessary to respect rate limits."""
        current_time = time.time()
        time_since_last_call = current_time - self.last_call_time
        
        if time_since_last_call < self.min_interval:
            sleep_time = self.min_interval - time_since_last_call
            time.sleep(sleep_time)
        
        self.last_call_time = time.time()


def batch_process_with_rate_limit(
    items: List[T],
    process_func: Callable[[List[T]], List[R]],
    batch_size: int = 20,
    calls_per_second: float = 10.0,
    max_retries: int = 3
) -> List[R]:
    """Process items in batches with rate limiting and retry logic."""
    rate_limiter = RateLimiter(calls_per_second)
    results = []
    batches = chunk_list(items, batch_size)
    
    for i, batch in enumerate(batches):
        logger.info(f"Processing batch {i + 1}/{len(batches)} ({len(batch)} items)")
        
        # Apply rate limiting
        rate_limiter.wait_if_needed()
        
        try:
            batch_results = retry_with_backoff(
                process_func,
                batch,
                max_retries=max_retries
            )
            results.extend(batch_results)
        except Exception as e:
            logger.error(f"Failed to process batch {i + 1}: {e}")
            # Continue with next batch instead of failing completely
            continue
    
    return results
