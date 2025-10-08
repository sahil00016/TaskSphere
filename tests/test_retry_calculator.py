import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta, timezone

from app.utils.retry import RetryCalculator
from app.db.models.task import Task, RetryStrategy


class TestRetryCalculator(unittest.TestCase):
    """
    Test the RetryCalculator utility class.
    """
    
    def setUp(self):
        """Set up test fixtures."""
        self.task = MagicMock(spec=Task)
        self.task.retries = 2
        self.task.retry_delay = 60
        self.task.retry_strategy = RetryStrategy.EXPONENTIAL
        self.task.max_retries = 5
        self.task.retry_max_delay = 3600
        self.task.retry_jitter = False
    
    def test_should_retry(self):
        """Test should_retry method."""
        # Test with retries < max_retries
        self.task.retry_strategy = RetryStrategy.EXPONENTIAL
        self.task.retries = 3
        self.task.max_retries = 5
        self.assertTrue(RetryCalculator.should_retry(self.task))
        
        # Test with retries >= max_retries
        self.task.retries = 5
        self.task.max_retries = 5
        self.assertFalse(RetryCalculator.should_retry(self.task))
        
        # Test with retry_strategy = NONE
        self.task.retry_strategy = RetryStrategy.NONE
        self.task.retries = 2
        self.task.max_retries = 5
        self.assertFalse(RetryCalculator.should_retry(self.task))
    
    def test_calculate_retry_delay_fixed(self):
        """Test calculate_retry_delay for FIXED strategy."""
        self.task.retry_strategy = RetryStrategy.FIXED
        self.task.retry_delay = 60
        self.task.retries = 3
        
        delay = RetryCalculator.calculate_retry_delay(self.task)
        self.assertEqual(delay, 60)
    
    def test_calculate_retry_delay_linear(self):
        """Test calculate_retry_delay for LINEAR strategy."""
        self.task.retry_strategy = RetryStrategy.LINEAR
        self.task.retry_delay = 60
        self.task.retries = 3
        
        delay = RetryCalculator.calculate_retry_delay(self.task)
        self.assertEqual(delay, 60 * 4)  # 60 * (retries + 1)
    
    def test_calculate_retry_delay_exponential(self):
        """Test calculate_retry_delay for EXPONENTIAL strategy."""
        self.task.retry_strategy = RetryStrategy.EXPONENTIAL
        self.task.retry_delay = 30
        self.task.retries = 3
        
        delay = RetryCalculator.calculate_retry_delay(self.task)
        self.assertEqual(delay, 30 * (2 ** 3))  # 30 * (2^3) = 240
    
    def test_max_delay_cap(self):
        """Test that delay is capped at max_delay."""
        self.task.retry_strategy = RetryStrategy.EXPONENTIAL
        self.task.retry_delay = 100
        self.task.retries = 10
        self.task.retry_max_delay = 1000
        
        delay = RetryCalculator.calculate_retry_delay(self.task)
        self.assertEqual(delay, 1000)  # Should be capped at max_delay
    
    @patch('random.uniform')
    def test_jitter(self, mock_uniform):
        """Test jitter is applied correctly."""
        self.task.retry_strategy = RetryStrategy.FIXED
        self.task.retry_delay = 100
        self.task.retry_jitter = True
        
        # Set up mock to return a predictable value
        mock_uniform.return_value = 1.1
        
        delay = RetryCalculator.calculate_retry_delay(self.task)
        self.assertEqual(delay, 110)  # 100 * 1.1 = 110
        mock_uniform.assert_called_once_with(0.8, 1.2)
    
    def test_calculate_next_retry_time(self):
        """Test calculate_next_retry_time method."""
        # Set up a task with a fixed delay of 60 seconds
        self.task.retry_strategy = RetryStrategy.FIXED
        self.task.retry_delay = 60
        self.task.retry_jitter = False
        
        # Instead of mocking datetime, we'll check that the next retry time is in the future
        # by the correct amount of time (approximately)
        before = datetime.now(timezone.utc)
        next_retry = RetryCalculator.calculate_next_retry_time(self.task)
        after = datetime.now(timezone.utc)
        
        # The next retry should be approximately 60 seconds in the future
        # Allow for a small delta for test execution time
        self.assertTrue(before + timedelta(seconds=59) <= next_retry <= after + timedelta(seconds=61))
        
        # Also check that we're using the right retry delay
        delta = (next_retry - before).total_seconds()
        self.assertTrue(59 <= delta <= 61)


if __name__ == "__main__":
    unittest.main()