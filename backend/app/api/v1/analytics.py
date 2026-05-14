import random
import uuid
from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import Role, get_member_in_org, require_role
from app.models.event import Event

router = APIRouter(prefix="/orgs/{org_id}", tags=["analytics"])

Granularity = Literal["hour", "day", "week"]

SAMPLE_EVENTS = [
    ("page_view", 60),
    ("api_call", 20),
    ("sign_up", 5),
    ("login", 15),
    ("purchase", 3),
    ("error", 4),
    ("dashboard_view", 8),
    ("export", 2),
]


@router.get("/analytics")
async def query_analytics(
    org_id: uuid.UUID,
    event_name: str = Query(..., description="Event name to aggregate"),
    from_ts: datetime = Query(default_factory=lambda: datetime.now(timezone.utc) - timedelta(days=7)),
    to_ts: datetime = Query(default_factory=lambda: datetime.now(timezone.utc)),
    granularity: Granularity = Query("day"),
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(
            func.date_trunc(granularity, Event.timestamp).label("bucket"),
            func.count(Event.id).label("count"),
        )
        .where(
            Event.org_id == org_id,
            Event.name == event_name,
            Event.timestamp >= from_ts,
            Event.timestamp <= to_ts,
        )
        .group_by(text("bucket"))
        .order_by(text("bucket"))
    )
    rows = result.all()
    return [{"bucket": r.bucket.isoformat(), "count": r.count} for r in rows]


@router.get("/analytics/event-names")
async def list_event_names(
    org_id: uuid.UUID,
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Event.name)
        .where(Event.org_id == org_id)
        .distinct()
        .order_by(Event.name)
    )
    return [r[0] for r in result.all()]


@router.get("/analytics/summary")
async def analytics_summary(
    org_id: uuid.UUID,
    from_ts: datetime = Query(default_factory=lambda: datetime.now(timezone.utc) - timedelta(days=7)),
    to_ts: datetime = Query(default_factory=lambda: datetime.now(timezone.utc)),
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Event.name, func.count(Event.id).label("count"))
        .where(
            Event.org_id == org_id,
            Event.timestamp >= from_ts,
            Event.timestamp <= to_ts,
        )
        .group_by(Event.name)
        .order_by(func.count(Event.id).desc())
    )
    rows = result.all()
    return [{"event_name": r.name, "count": r.count} for r in rows]


@router.get("/events")
async def list_events(
    org_id: uuid.UUID,
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    event_name: str | None = Query(None),
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    q = select(Event).where(Event.org_id == org_id)
    if event_name:
        q = q.where(Event.name == event_name)
    q = q.order_by(Event.timestamp.desc()).limit(limit).offset(offset)
    result = await db.execute(q)
    events = result.scalars().all()
    return [
        {
            "id": str(e.id),
            "name": e.name,
            "timestamp": e.timestamp.isoformat(),
            "distinct_id": e.distinct_id,
            "source": e.source,
            "properties": e.properties,
        }
        for e in events
    ]


@router.post("/seed", status_code=202)
async def seed_sample_data(
    org_id: uuid.UUID,
    _member=Depends(require_role(Role.admin)),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    events: list[Event] = []

    existing = await db.execute(select(func.count(Event.id)).where(Event.org_id == org_id))
    if existing.scalar() >= 1000:
        return {"detail": "Sample data already loaded", "inserted": 0}

    user_ids = [f"user_{i}" for i in range(1, 51)]
    for day_offset in range(30):
        day = now - timedelta(days=day_offset)
        weekday = day.weekday()
        volume_mult = 1.0 if weekday < 5 else 0.5

        for event_name, base_rate in SAMPLE_EVENTS:
            count = max(1, int(base_rate * volume_mult * random.uniform(0.7, 1.3)))
            for _ in range(count):
                ts = day.replace(
                    hour=random.randint(0, 23),
                    minute=random.randint(0, 59),
                    second=random.randint(0, 59),
                )
                events.append(
                    Event(
                        org_id=org_id,
                        name=event_name,
                        timestamp=ts,
                        distinct_id=random.choice(user_ids),
                        source="api",
                        properties={
                            "page": random.choice(["/home", "/dashboard", "/pricing", "/docs", "/blog"]),
                            "browser": random.choice(["Chrome", "Firefox", "Safari", "Edge"]),
                            "country": random.choice(["US", "UK", "DE", "IN", "CA", "AU"]),
                        },
                    )
                )

    db.add_all(events)
    await db.commit()
    return {"detail": "Sample data loaded", "inserted": len(events)}
