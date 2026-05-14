import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, UploadFile, File, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_org_from_api_key
from app.schemas.event import EventBatchIn, EventIn, EventOut
from app.services import event_service
from app.tasks.event_tasks import process_events
from app.services.realtime import manager

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/events", status_code=status.HTTP_202_ACCEPTED)
async def ingest_single_event(
    data: EventIn,
    background_tasks: BackgroundTasks,
    api_key=Depends(get_org_from_api_key),
    db: AsyncSession = Depends(get_db),
):
    org_id: uuid.UUID = api_key.org_id
    event = await event_service.ingest_single(org_id, data, db)

    background_tasks.add_task(
        manager.broadcast_to_org,
        str(org_id),
        {"type": "new_event", "event": {"id": str(event.id), "name": event.name}},
    )
    process_events.delay(str(org_id), [str(event.id)])

    return {"accepted": 1, "event_id": str(event.id)}


@router.post("/events/batch", status_code=status.HTTP_202_ACCEPTED)
async def ingest_batch_events(
    data: EventBatchIn,
    background_tasks: BackgroundTasks,
    api_key=Depends(get_org_from_api_key),
    db: AsyncSession = Depends(get_db),
):
    org_id: uuid.UUID = api_key.org_id
    count = await event_service.ingest_batch(org_id, data, db)
    process_events.delay(str(org_id), [])  # trigger enrichment pass
    return {"accepted": count}


@router.post("/csv", status_code=status.HTTP_202_ACCEPTED)
async def ingest_csv(
    file: UploadFile = File(...),
    api_key=Depends(get_org_from_api_key),
    db: AsyncSession = Depends(get_db),
):
    org_id: uuid.UUID = api_key.org_id
    count = await event_service.ingest_csv(org_id, file, db)
    return {"accepted": count}
