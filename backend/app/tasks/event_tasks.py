import logging

from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.event_tasks.process_events", bind=True, max_retries=3)
def process_events(self, org_id: str, event_ids: list[str]) -> dict:
    try:
        logger.info("Processing %d events for org %s", len(event_ids), org_id)
        return {"processed": len(event_ids), "org_id": org_id}
    except Exception as exc:
        logger.exception("Event processing failed for org %s", org_id)
        raise self.retry(exc=exc, countdown=2 ** self.request.retries)
