import csv
import io
import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.event import Event
from app.schemas.event import EventBatchIn, EventIn


def _normalize_event(org_id: uuid.UUID, ev: EventIn, source: str = "api") -> Event:
    return Event(
        org_id=org_id,
        name=ev.name,
        timestamp=ev.timestamp or datetime.now(timezone.utc),
        distinct_id=ev.distinct_id,
        properties=ev.properties,
        source=source,
    )


async def ingest_batch(org_id: uuid.UUID, data: EventBatchIn, db: AsyncSession) -> int:
    events = [_normalize_event(org_id, ev) for ev in data.events]
    db.add_all(events)
    await db.commit()
    return len(events)


async def ingest_single(org_id: uuid.UUID, data: EventIn, db: AsyncSession) -> Event:
    event = _normalize_event(org_id, data)
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return event


async def ingest_csv(org_id: uuid.UUID, file: UploadFile, db: AsyncSession) -> int:
    REQUIRED = {"name"}
    RESERVED = {"name", "timestamp", "distinct_id"}

    content = await file.read()
    try:
        text = content.decode("utf-8-sig")  # handle BOM
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="CSV must be UTF-8 encoded")

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or not REQUIRED.issubset(set(reader.fieldnames)):
        raise HTTPException(status_code=400, detail="CSV missing required column: name")

    events: list[Event] = []
    for i, row in enumerate(reader):
        if not row.get("name"):
            raise HTTPException(status_code=400, detail=f"Row {i + 2}: missing event name")

        ts_raw = row.get("timestamp")
        try:
            ts = datetime.fromisoformat(ts_raw) if ts_raw else datetime.now(timezone.utc)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Row {i + 2}: invalid timestamp '{ts_raw}'")

        properties = {k: v for k, v in row.items() if k not in RESERVED and v}
        events.append(
            Event(
                org_id=org_id,
                name=row["name"],
                timestamp=ts,
                distinct_id=row.get("distinct_id") or None,
                properties=properties,
                source="csv",
            )
        )

    db.add_all(events)
    await db.commit()
    return len(events)
