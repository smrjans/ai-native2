"""
Celery application configuration for HelpDeskPro RAG system.
"""

from celery import Celery
from app.config import settings

# Create Celery instance
celery_app = Celery(
    "helpdeskpro_rag",
    broker=settings.redis_url,
    backend=settings.celery_result_backend,
    include=[
        "app.workers.document_processing",
        "app.workers.rag_processing",
        "app.workers.notification_processing"
    ]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    result_expires=3600,  # 1 hour
)

# Task routing
celery_app.conf.task_routes = {
    "app.workers.document_processing.*": {"queue": "document_processing"},
    "app.workers.rag_processing.*": {"queue": "rag_processing"},
    "app.workers.notification_processing.*": {"queue": "notifications"},
}

if __name__ == "__main__":
    celery_app.start()
