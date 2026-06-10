from celery import Celery

from app.core.config import get_settings

settings = get_settings()
celery_app = Celery(
    "neurodrive",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)
celery_app.conf.task_routes = {
    "app.worker.score_fraud_signal": {"queue": "risk"},
    "app.worker.send_notification": {"queue": "notifications"},
}


@celery_app.task(name="app.worker.score_fraud_signal")
def score_fraud_signal(signal_id: int) -> dict:
    return {"signal_id": signal_id, "status": "queued_for_model_scoring"}


@celery_app.task(name="app.worker.send_notification")
def send_notification(notification_id: int) -> dict:
    return {"notification_id": notification_id, "status": "queued_for_delivery"}
