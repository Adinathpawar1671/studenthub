from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from backend.config import settings
from backend.database import get_db
from backend.models import User, UserRole
from backend.schemas import TokenData

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login", auto_error=False)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return len(plain_password.encode()) <= 72 and pwd_context.verify(plain_password, hashed_password)
    except ValueError:
        return False

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.ALGORITHM)
    return encoded_jwt

def get_current_user(request: Request, token: Optional[str] = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    if not token:
        token = request.cookies.get("studenthub_session")
        if token and request.method not in ("GET", "HEAD", "OPTIONS"):
            import secrets
            csrf = request.cookies.get("studenthub_csrf", "")
            if not csrf or not secrets.compare_digest(csrf, request.headers.get("X-CSRF-Token", "")):
                raise HTTPException(403, "CSRF validation failed")
    if not token:
        raise HTTPException(401, "Authentication required")
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        role_str: str = payload.get("role")
        space_id: Optional[int] = payload.get("space_id")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username, role=UserRole(role_str) if role_str else None, space_id=space_id)
    except (JWTError, ValueError):
        raise credentials_exception

    user = db.query(User).filter(User.username == token_data.username).first()
    if user is None or not user.is_active or payload.get("ver") != user.session_version:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive or non-existent"
        )
    return user

def require_super_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.must_change_password:
        raise HTTPException(403, "Change your temporary password first")
    if current_user.role != UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: Super Admin role required"
        )
    return current_user

def require_space_manager(current_user: User = Depends(get_current_user)) -> User:
    if current_user.must_change_password:
        raise HTTPException(403, "Change your temporary password first")
    if current_user.role not in [UserRole.SPACE_MANAGER, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: Manager or Admin role required"
        )
    return current_user

def verify_space_access(space_id: int, current_user: User = Depends(get_current_user)):
    """
    Enforces space ownership:
    - Super Admin can access any space.
    - Space Manager can ONLY access their assigned space_id.
    """
    if current_user.role == UserRole.SUPER_ADMIN:
        return True
    if current_user.space_id != space_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: You are not authorized to manage this Space"
        )
    return True
