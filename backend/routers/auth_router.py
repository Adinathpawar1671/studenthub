import logging
import time
from threading import Lock
from collections import OrderedDict
from fastapi import Request, Response
from pydantic import BaseModel, Field
import secrets
from backend.config import settings
from backend.auth import get_password_hash
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import User, AuditEvent
from backend.schemas import LoginRequest, Token, UserResponse
from backend.auth import verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

attempts = OrderedDict()
lock = Lock()
logger = logging.getLogger(__name__)

def limit_login(key):
    now = time.monotonic()
    with lock:
        while attempts and next(iter(attempts.values()))[0] <= now - 60:
            attempts.popitem(last=False)
        start, count = attempts.get(key, (now, 0))
        if count >= 10 or (key not in attempts and len(attempts) >= 10000):
            raise HTTPException(429, "Too many login attempts", headers={"Retry-After": "60"})
        attempts[key] = (start, count + 1)

@router.post("/login", response_model=Token)
def login(credentials: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    limit_login(request.client.host if request.client else "unknown")
    user = db.query(User).filter(User.username == credentials.username).first()
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account has been disabled by Super Admin"
        )

    logger.info("Successful login for user id=%s", user.id)
    db.add(AuditEvent(actor_id=user.id,action="auth.login",target=str(user.id)))
    db.commit()
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role.value, "space_id": user.space_id, "ver": user.session_version}
    )

    browser = request.headers.get("X-StudentHub-Client") == "browser"
    if browser:
        secure = settings.ENVIRONMENT == "production"
        response.set_cookie("studenthub_session", access_token, httponly=True, secure=secure, samesite="strict", max_age=1800)
        response.set_cookie("studenthub_csrf", secrets.token_urlsafe(32), secure=secure, samesite="strict", max_age=1800)
    return Token(
        access_token=None if browser else access_token,
        token_type="bearer",
        role=user.role,
        username=user.username,
        space_id=user.space_id
    )

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

class PasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(min_length=12, max_length=72)

@router.post("/change-password")
def change_password(data: PasswordChange, response: Response, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(data.old_password, user.password_hash) or not 12 <= len(data.new_password.encode()) <= 72 or data.old_password == data.new_password:
        raise HTTPException(400, "Invalid current or new password")
    user.password_hash = get_password_hash(data.new_password)
    user.must_change_password = False
    user.session_version += 1
    db.commit()
    response.delete_cookie("studenthub_session")
    response.delete_cookie("studenthub_csrf")
    return {"message": "Password changed; sign in again"}

@router.post("/logout")
def logout(response: Response, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.session_version += 1
    db.commit()
    response.delete_cookie("studenthub_session")
    response.delete_cookie("studenthub_csrf")
    return {"message": "Signed out"}
