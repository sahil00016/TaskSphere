from celery import Celery
import os

# Create Celery instance
celery_app = Celery(
    "tasksphere_worker",
    broker=os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672//"),
    backend=os.getenv("REDIS_URL", "redis://redis:6379/0"),
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_queues={
        "high": {"exchange": "high", "routing_key": "high.#"},
        "default": {"exchange": "default", "routing_key": "default.#"},
        "low": {"exchange": "low", "routing_key": "low.#"},
        "retry": {"exchange": "retry", "routing_key": "retry.#"},
    },
    task_default_queue="default",
    task_default_exchange="default",
    task_default_routing_key="default.tasks",
)