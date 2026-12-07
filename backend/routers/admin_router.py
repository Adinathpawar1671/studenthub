import secrets
import string
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User, Space, Notice, UserRole, AuditEvent
from backend.schemas import (
    SpaceCreate, SpaceUpdate, SpaceResponse,
    UserCreate, UserUpdate, UserResponse, ManagerCredentialResponse,
    NoticeResponse, NoticeUpdate
)
from backend.auth import require_super_admin, get_password_hash

router = APIRouter(prefix="/api/admin", tags=["Super Admin Portal"])

def generate_temp_password(length: int = 8) -> str:
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

# --- Dashboard Stats ---
@router.get("/stats")
def get_admin_stats(
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db)
):
    total_spaces = db.query(Space).count()
    active_spaces = db.query(Space).filter(Space.is_active == True).count()
    total_managers = db.query(User).filter(User.role == UserRole.SPACE_MANAGER).count()
    active_managers = db.query(User).filter(User.role == UserRole.SPACE_MANAGER, User.is_active == True).count()
    total_notices = db.query(Notice).count()

    return {
        "spaces": {"total": total_spaces, "active": active_spaces},
        "managers": {"total": total_managers, "active": active_managers},
        "notices": {"total": total_notices}
    }

# --- Space Management ---
@router.get("/spaces", response_model=List[SpaceResponse])
def get_all_spaces_admin(
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db)
):
    return db.query(Space).order_by(Space.created_at.desc()).all()

@router.post("/spaces", response_model=SpaceResponse, status_code=status.HTTP_201_CREATED)
def create_space_admin(
    space_in: SpaceCreate,
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db)
):
    new_space = Space(
        name=space_in.name,
        description=space_in.description,
        college=space_in.college,
        type=space_in.type,
        is_active=True
    )
    db.add(new_space)
    db.add(AuditEvent(actor_id=admin.id, action="admin."+__import__("sys")._getframe().f_code.co_name,target="admin mutation"))
    db.commit()
    db.refresh(new_space)
    return new_space

@router.put("/spaces/{space_id}", response_model=SpaceResponse)
def update_space_admin(
    space_id: int,
    space_in: SpaceUpdate,
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db)
):
    space = db.query(Space).filter(Space.id == space_id).first()
    if not space:
        raise HTTPException(status_code=404, detail="Space not found")

    update_data = space_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(space, field, value)

    db.add(AuditEvent(actor_id=admin.id, action="admin."+__import__("sys")._getframe().f_code.co_name,target="admin mutation"))
    db.commit()
    db.refresh(space)
    return space

# --- Manager Management ---
@router.get("/managers", response_model=List[UserResponse])
def get_all_managers_admin(
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db)
):
    return db.query(User).filter(User.role == UserRole.SPACE_MANAGER).order_by(User.created_at.desc()).all()

@router.post("/managers", response_model=ManagerCredentialResponse, status_code=status.HTTP_201_CREATED)
def create_manager_admin(
    user_in: UserCreate,
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db)
):
    existing = db.query(User).filter(User.username == user_in.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")

    temp_password = user_in.password or generate_temp_password(16)

    if not 12 <= len(temp_password.encode()) <= 72:
        raise HTTPException(422, "Password must be 12–72 bytes")
    if user_in.space_id and not db.get(Space, user_in.space_id):
        raise HTTPException(422, "Invalid space")
    new_user = User(
        username=user_in.username,
        password_hash=get_password_hash(temp_password),
        must_change_password=True,
        full_name=user_in.full_name, email=user_in.email, office_location=user_in.office_location, bio=user_in.bio,
        role=UserRole.SPACE_MANAGER,
        space_id=user_in.space_id,
        is_active=True
    )
    db.add(new_user)
    db.add(AuditEvent(actor_id=admin.id, action="admin."+__import__("sys")._getframe().f_code.co_name,target="admin mutation"))
    db.commit()
    db.refresh(new_user)

    return ManagerCredentialResponse(
        user=UserResponse.model_validate(new_user),
        temporary_password=temp_password
    )

@router.put("/managers/{manager_id}", response_model=UserResponse)
def update_manager_admin(
    manager_id: int,
    user_in: UserUpdate,
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db)
):
    manager = db.query(User).filter(User.id == manager_id, User.role == UserRole.SPACE_MANAGER).first()
    if not manager:
        raise HTTPException(status_code=404, detail="Manager not found")

    update_data = user_in.model_dump(exclude_unset=True)
    if update_data.get("space_id") and not db.get(Space, update_data["space_id"]):
        raise HTTPException(422, "Invalid space")
    if "is_active" in update_data or "space_id" in update_data:
        manager.session_version += 1
    for field, value in update_data.items():
        setattr(manager, field, value)

    db.add(AuditEvent(actor_id=admin.id, action="admin."+__import__("sys")._getframe().f_code.co_name,target="admin mutation"))
    db.commit()
    db.refresh(manager)
    return manager

# --- Notice Management (Platform Override) ---
@router.get("/notices", response_model=List[NoticeResponse])
def get_all_notices_admin(
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db)
):
    notices = db.query(Notice).order_by(Notice.created_at.desc()).all()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    res = []
    for n in notices:
        n_dict = NoticeResponse.model_validate(n)
        n_dict.space_name = n.space.name
        n_dict.space_type = n.space.type
        n_dict.is_expired = bool(n.expires_at and n.expires_at <= now)
        res.append(n_dict)
    return res

@router.put("/notices/{notice_id}", response_model=NoticeResponse)
def update_notice_admin(
    notice_id: int,
    notice_in: NoticeUpdate,
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db)
):
    notice = db.query(Notice).filter(Notice.id == notice_id).first()
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    update_data = notice_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(notice, field, value)

    notice.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.add(AuditEvent(actor_id=admin.id, action="admin."+__import__("sys")._getframe().f_code.co_name,target="admin mutation"))
    db.commit()
    db.refresh(notice)

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    res = NoticeResponse.model_validate(notice)
    res.space_name = notice.space.name
    res.space_type = notice.space.type
    res.is_expired = bool(notice.expires_at and notice.expires_at <= now)
    return res

@router.delete("/notices/{notice_id}")
def delete_notice_admin(
    notice_id: int,
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db)
):
    notice = db.query(Notice).filter(Notice.id == notice_id).first()
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    notice.is_hidden = True
    db.add(AuditEvent(actor_id=admin.id, action="admin."+__import__("sys")._getframe().f_code.co_name,target="admin mutation"))
    db.commit()
    return {"message": "Notice archived by Super Admin", "id": notice_id}

@router.post("/managers/{manager_id}/reset-password")
def reset_manager_password(manager_id: int, admin: User = Depends(require_super_admin), db: Session = Depends(get_db)):
    manager = db.query(User).filter(User.id == manager_id, User.role == UserRole.SPACE_MANAGER).first()
    if not manager:
        raise HTTPException(404, "Manager not found")
    password = generate_temp_password(20)
    manager.password_hash = get_password_hash(password)
    manager.must_change_password = True
    manager.session_version += 1
    db.add(AuditEvent(actor_id=admin.id, action="admin."+__import__("sys")._getframe().f_code.co_name,target="admin mutation"))
    db.commit()
    return {"temporary_password": password}
