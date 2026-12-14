from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.core.config import settings
from backend.app.core.database import get_session
from backend.app.modules.auth.dependencies import get_current_user, require_csrf
from backend.app.modules.auth.models import Company, CompanyMembership, User, UserSession
from backend.app.modules.auth.schemas import LoginRequest, RegisterRequest
from backend.app.modules.auth.security import create_csrf_token, create_session_token, hash_password, hash_session_token, session_expiry, verify_password

router = APIRouter(prefix="/auth", tags=["authentication"])

def set_session_cookies(response: Response, session_token: str, csrf_token: str) -> None:
    response.set_cookie(
        "morada_session", session_token, httponly=True, secure=settings.session_cookie_secure,
        samesite="lax", max_age=settings.session_ttl_days * 86400, path="/",
    )
    response.set_cookie(
        "morada_csrf", csrf_token, httponly=False, secure=settings.session_cookie_secure,
        samesite="lax", max_age=settings.session_ttl_days * 86400, path="/",
    )

def user_payload(user: User) -> dict:
    return {
        "id": str(user.id), "full_name": user.full_name, "email": user.email,
        "account_type": user.account_type, "company_id": str(user.company_id) if user.company_id else None,
        "is_admin": user.is_admin,
    }

async def create_login_session(user: User, session: AsyncSession, response: Response) -> None:
    raw_token = create_session_token()
    csrf_token = create_csrf_token()
    session.add(UserSession(
        user_id=user.id, token_hash=hash_session_token(raw_token),
        expires_at=session_expiry(settings.session_ttl_days),
    ))
    await session.commit()
    set_session_cookies(response, raw_token, csrf_token)

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, response: Response, session: AsyncSession = Depends(get_session)):
    email = str(payload.email).lower()
    existing = await session.scalar(select(User.id).where(User.email == email))
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists")

    try:
        company = None
        if payload.account_type == "company":
            company = Company(name=payload.company_name or "", status="active")
            session.add(company)
            await session.flush()

        password_hash = await run_in_threadpool(hash_password, payload.password)
        user = User(
            full_name=payload.full_name.strip(), email=email, password_hash=password_hash,
            account_type=payload.account_type, company_id=company.id if company else None,
        )
        session.add(user)
        await session.flush()
        if company:
            session.add(CompanyMembership(company_id=company.id, user_id=user.id, role="owner"))
        await create_login_session(user, session, response)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists")
    return user_payload(user)

@router.post("/login")
async def login(payload: LoginRequest, response: Response, session: AsyncSession = Depends(get_session)):
    email = str(payload.email).lower()
    user = await session.scalar(select(User).where(User.email == email))
    valid = False
    if user is not None:
        valid = await run_in_threadpool(verify_password, user.password_hash, payload.password)
    if not valid or user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    await create_login_session(user, session, response)
    return user_payload(user)

@router.get("/me")
async def me(user: User = Depends(get_current_user)):
    return user_payload(user)

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_csrf)])
async def logout(
    request: Request,
    response: Response,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    token = request.cookies.get("morada_session")
    record = await session.scalar(select(UserSession).where(UserSession.token_hash == hash_session_token(token or "")))
    if record and record.revoked_at is None:
        record.revoked_at = datetime.now(timezone.utc)
        await session.commit()
    response.delete_cookie("morada_session", path="/", samesite="lax")
    response.delete_cookie("morada_csrf", path="/", samesite="lax")
