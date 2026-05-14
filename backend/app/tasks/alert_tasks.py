import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.models.alert import Alert, AlertEvent, AlertStatus
from app.models.event import Event
from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)
settings = get_settings()

_sync_url = settings.DATABASE_URL.replace("+asyncpg", "")
_engine = create_engine(_sync_url, pool_pre_ping=True)
_SyncSession = sessionmaker(bind=_engine)

_OPERATORS = {
    "gt": lambda v, t: v > t,
    "gte": lambda v, t: v >= t,
    "lt": lambda v, t: v < t,
    "lte": lambda v, t: v <= t,
}


def _evaluate_query(org_id, query_config: dict, since: datetime, session: Session) -> float:
    event_name = query_config.get("event_name", "")
    stmt = select(func.count()).select_from(Event).where(
        Event.org_id == org_id,
        Event.name == event_name,
        Event.timestamp >= since,
    )
    return float(session.execute(stmt).scalar() or 0)


@celery_app.task(name="app.tasks.alert_tasks.evaluate_all_alerts")
def evaluate_all_alerts() -> dict:
    now = datetime.now(timezone.utc)
    triggered_count = 0

    with _SyncSession() as session:
        alerts = session.execute(
            select(Alert).where(Alert.status.in_([AlertStatus.active, AlertStatus.triggered]))
        ).scalars().all()

        for alert in alerts:
            try:
                since = now - timedelta(minutes=alert.duration_minutes)
                value = _evaluate_query(alert.org_id, alert.query_config, since, session)
                op = _OPERATORS.get(alert.condition)
                if not op:
                    continue

                condition_met = op(value, alert.threshold)

                if condition_met and alert.status != AlertStatus.triggered:
                    alert.status = AlertStatus.triggered
                    session.add(AlertEvent(
                        alert_id=alert.id,
                        status=AlertStatus.triggered,
                        triggered_value=value,
                        message=f"{alert.name}: value {value} {alert.condition} {alert.threshold}",
                    ))
                    triggered_count += 1
                    _send_notifications(alert, value)

                elif not condition_met and alert.status == AlertStatus.triggered:
                    alert.status = AlertStatus.resolved
                    session.add(AlertEvent(
                        alert_id=alert.id,
                        status=AlertStatus.resolved,
                        triggered_value=value,
                    ))

            except Exception:
                logger.exception("Error evaluating alert %s", alert.id)

        session.commit()

    return {"evaluated": len(alerts), "triggered": triggered_count}


def _send_notifications(alert: Alert, value: float) -> None:
    config = alert.notification_config or {}

    if config.get("in_app"):
        pass

    if config.get("webhook_url"):
        _send_webhook.delay(str(alert.id), config["webhook_url"], value)

    if config.get("email"):
        _send_email_alert.delay(str(alert.id), config["email"], value)


@celery_app.task(name="app.tasks.alert_tasks.send_webhook", bind=True, max_retries=3)
def _send_webhook(self, alert_id: str, url: str, value: float) -> None:
    import httpx

    payload = {"alert_id": alert_id, "triggered_value": value, "source": "wexa-analytics"}
    try:
        with httpx.Client(timeout=10) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
    except Exception as exc:
        raise self.retry(exc=exc, countdown=30)


@celery_app.task(name="app.tasks.alert_tasks.send_email_alert", bind=True, max_retries=3)
def _send_email_alert(self, alert_id: str, recipients: list[str], value: float) -> None:
    logger.info("Would send alert email for %s to %s (value: %s)", alert_id, recipients, value)
