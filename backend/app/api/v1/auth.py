from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, get_current_user_from_refresh
from app.core.security import create_access_token, create_refresh_token
from app.schemas.auth import LoginRequest, SignupRequest, TokenResponse, UserOut
from app.services import auth_service
from app.services.auth_service import AuthError

router = APIRouter(prefix="/auth", tags=["auth"])

_REFRESH_COOKIE = "refresh_token"
_COOKIE_OPTS = dict(httponly=True, secure=True, samesite="lax", max_age=60 * 60 * 24 * 7)


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def signup(data: SignupRequest, response: Response, db: AsyncSession = Depends(get_db)):
    try:
        user, org, access, refresh = await auth_service.signup(data, db)
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc))

    response.set_cookie(_REFRESH_COOKIE, refresh, **_COOKIE_OPTS)
    return TokenResponse(access_token=access)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, response: Response, db: AsyncSession = Depends(get_db)):
    try:
        user, access, refresh = await auth_service.login(data, db)
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc))

    response.set_cookie(_REFRESH_COOKIE, refresh, **_COOKIE_OPTS)
    return TokenResponse(access_token=access)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(response: Response, user=Depends(get_current_user_from_refresh)):
    access = create_access_token(str(user.id))
    refresh = create_refresh_token(str(user.id))
    response.set_cookie(_REFRESH_COOKIE, refresh, **_COOKIE_OPTS)
    return TokenResponse(access_token=access)


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie(_REFRESH_COOKIE)
    return {"detail": "Logged out"}


@router.get("/me", response_model=UserOut)
async def me(user=Depends(get_current_user)):
    return user
