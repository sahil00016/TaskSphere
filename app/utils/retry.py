import random
import math
from datetime import datetime, timedelta, timezone
from typing import Optional

from app.db.models.task import Task, RetryStrategy


class RetryCalculator:
    """
    Utility class for calculating retry delays based on different strategies.
    """

    @staticmethod
    def calculate_next_retry_time(task: Task) -> datetime:
        """
        Calculate the next retry time based on the task's retry strategy.
        """
        delay_seconds = RetryCalculator.calculate_retry_delay(task)
        return datetime.now(timezone.utc) + timedelta(seconds=delay_seconds)

    @staticmethod
    def calculate_retry_delay(task: Task) -> int:
        """
        Calculate the delay before the next retry attempt based on the retry strategy.
        """
        if task.retry_strategy == RetryStrategy.NONE:
            return 0

        if task.retry_strategy == RetryStrategy.FIXED:
            delay = task.retry_delay
        elif task.retry_strategy == RetryStrategy.LINEAR:
            # Linear backoff: delay increases by a fixed amount each time
            delay = task.retry_delay * (task.retries + 1)
        elif task.retry_strategy == RetryStrategy.EXPONENTIAL:
            # Exponential backoff: delay doubles each time
            delay = task.retry_delay * (2 ** task.retries)
        else:
            # Default to fixed delay
            delay = task.retry_delay

        # Apply jitter if enabled (helps prevent thundering herd problem)
        if task.retry_jitter:
            jitter_factor = random.uniform(0.8, 1.2)
            delay = int(delay * jitter_factor)

        # Ensure delay doesn't exceed maximum
        return min(delay, task.retry_max_delay)

    @staticmethod
    def should_retry(task: Task, error: Optional[Exception] = None) -> bool:
        """
        Determine if a task should be retried based on its configuration and error.
        """
        # Don't retry if retry strategy is none
        if task.retry_strategy == RetryStrategy.NONE:
            return False

        # Don't retry if max retries reached
        if task.retries >= task.max_retries:
            return False

        # TODO: Add more sophisticated error-based retry logic here
        # For example, some errors might not be worth retrying (authentication errors)
        # while others (network timeouts) would be good candidates for retry

        return True