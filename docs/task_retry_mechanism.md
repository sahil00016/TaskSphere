# Task Retry Mechanism

This document describes the task retry mechanism implemented in TaskSphere.

## Overview

The retry mechanism allows failed tasks to be automatically retried according to configurable retry policies. This improves the reliability of workflows by handling transient failures gracefully.

## Retry Strategies

TaskSphere supports the following retry strategies:

- **None**: No retries are attempted
- **Fixed**: Each retry uses the same delay
- **Linear**: Delay increases linearly with each retry
- **Exponential**: Delay increases exponentially with each retry (recommended for most cases)

## Retry Configuration

Tasks can be configured with the following retry parameters:

- `max_retries`: Maximum number of retry attempts (default: 3)
- `retry_delay`: Base time in seconds to wait before retrying (default: 60)
- `retry_strategy`: The strategy to use for calculating retry delays (default: EXPONENTIAL)
- `retry_max_delay`: Maximum delay between retries in seconds (default: 3600)
- `retry_jitter`: Whether to add random jitter to retry delays to prevent thundering herd problems (default: true)

## Retry Process

1. When a task fails, the system checks if it should be retried based on:
   - The task's retry strategy
   - The current retry count vs. the maximum retry count
   - The type of error encountered

2. If the task should be retried:
   - The retry count is incremented
   - The retry delay is calculated based on the strategy
   - The task is scheduled for retry after the calculated delay
   - The task status is set to RETRY

3. When the retry is triggered:
   - The task status is updated to RETRYING
   - The task is executed again with the same input parameters
   - If successful, the task status is set to SUCCESS
   - If failed, the retry process starts again

## Exponential Backoff Algorithm

The exponential backoff algorithm increases the delay between retries exponentially:

```
delay = base_delay * (2 ^ retry_count)
```

For example, with a base delay of 10 seconds:
- First retry: 10 seconds
- Second retry: 20 seconds
- Third retry: 40 seconds

With jitter enabled, a random factor between 0.8 and 1.2 is applied to avoid thundering herd problems.

## API Endpoints

The following API endpoints are available for managing task retries:

- `POST /task-retries/{workflow_id}/{task_id}/retry`: Manually trigger a retry for a failed task
- `GET /task-retries/{workflow_id}/{task_id}/retry-history`: Get the retry history for a task

## Example

```json
{
  "name": "API Call Task",
  "type": "api_call",
  "config": {
    "url": "https://api.example.com/data",
    "method": "GET"
  },
  "order_index": 1,
  "max_retries": 5,
  "retry_delay": 30,
  "retry_strategy": "exponential",
  "retry_max_delay": 1800,
  "retry_jitter": true
}
```

This task will retry up to 5 times with exponential backoff starting at 30 seconds, with a maximum delay of 30 minutes, and with jitter enabled.

## Best Practices

1. Use exponential backoff for most tasks, especially for external API calls
2. Enable jitter for services with multiple instances to prevent thundering herd problems
3. Set reasonable max retries and max delays based on your workflow's time sensitivity
4. Consider implementing custom error handling for certain types of errors that shouldn't be retried
5. Use the retry history API to monitor and troubleshoot failing tasks