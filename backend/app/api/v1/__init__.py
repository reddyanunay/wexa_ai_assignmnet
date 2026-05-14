from fastapi import APIRouter

from app.api.v1 import auth, organizations, events, dashboards, alerts, websockets, api_keys, public, analytics

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(organizations.router)
api_router.include_router(events.router)
api_router.include_router(dashboards.router)
api_router.include_router(alerts.router)
api_router.include_router(api_keys.router)
api_router.include_router(websockets.router)
api_router.include_router(public.router)
api_router.include_router(analytics.router)
