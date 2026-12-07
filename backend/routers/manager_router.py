from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User, Notice, Space, UserRole, AuditEvent
from backend.schemas import NoticeCreate, NoticeUpdate, NoticeResponse, SpaceResponse
from backend.auth import require_space_manager

router = APIRouter(prefix="/api/manager", tags=["Manager Portal"])

@router.get("/me")
def get_manager_me(
    current_user: User = Depends(require_space_manager),
    db: Session = Depends(get_db)
):
    if not current_user.space_id and current_user.role != UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Manager account is not assigned to any Space"
        )

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    total_notices = 0
    active_notices = 0
    expired_notices = 0

    if current_user.role == UserRole.SUPER_ADMIN:
        space = db.query(Space).first()
        all_notices = db.query(Notice).all()
    elif current_user.space_id:
        space = db.query(Space).filter(Space.id == current_user.space_id).first()
        all_notices = db.query(Notice).filter(Notice.space_id == current_user.space_id).all()
    else:
        space = None
        all_notices = []

    total_notices = len(all_notices)
    for n in all_notices:
        if n.expires_at and n.expires_at <= now:
            expired_notices += 1
        else:
            active_notices += 1

    return {
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "role": current_user.role
        },
        "space": SpaceResponse.model_validate(space) if space else None,
        "stats": {
            "total_notices": total_notices,
            "active_notices": active_notices,
            "expired_notices": expired_notices
        }
    }

@router.get("/notices", response_model=List[NoticeResponse])
def get_manager_notices(
    current_user: User = Depends(require_space_manager),
    db: Session = Depends(get_db)
):
    # If super admin accesses manager endpoint without space_id, return all
    if current_user.role == UserRole.SUPER_ADMIN and not current_user.space_id:
        notices = db.query(Notice).order_by(Notice.created_at.desc()).all()
    else:
        if not current_user.space_id:
            raise HTTPException(status_code=400, detail="Manager has no assigned space")
        notices = db.query(Notice).filter(Notice.space_id == current_user.space_id).order_by(Notice.created_at.desc()).all()

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    res = []
    for n in notices:
        n_dict = NoticeResponse.model_validate(n)
        n_dict.space_name = n.space.name
        n_dict.space_type = n.space.type
        n_dict.is_expired = bool(n.expires_at and n.expires_at <= now)
        res.append(n_dict)
    return res

@router.post("/notices", response_model=NoticeResponse, status_code=status.HTTP_201_CREATED)
def create_notice(
    notice_in: NoticeCreate,
    current_user: User = Depends(require_space_manager),
    db: Session = Depends(get_db)
):
    if current_user.role == UserRole.SUPER_ADMIN:
        if notice_in.space_id:
            target_space_id = notice_in.space_id
        else:
            first_space = db.query(Space).filter(Space.is_active == True).first()
            if not first_space:
                raise HTTPException(status_code=400, detail="No active Space found to attach notice")
            target_space_id = first_space.id
    else:
        if not current_user.space_id:
            raise HTTPException(status_code=400, detail="Space Manager has no assigned Space")
        target_space_id = current_user.space_id

    if not db.query(Space).filter(Space.id == target_space_id, Space.is_active == True).first():
        raise HTTPException(400, "Space not found or inactive")

    # Create Notice with backend-enforced author and space_id
    new_notice = Notice(
        space_id=target_space_id,
        author_id=current_user.id,
        title=notice_in.title,
        description=notice_in.description,
        category=notice_in.category,
        is_important=notice_in.is_important,
        attachment_url=notice_in.attachment_url,
        expires_at=notice_in.expires_at,
        is_hidden=False
    )

    db.add(new_notice)
    db.add(AuditEvent(actor_id=current_user.id,action="notice."+__import__("sys")._getframe().f_code.co_name,target=str(target_space_id if "target_space_id" in locals() else notice.id)))
    db.commit()
    db.refresh(new_notice)

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    res = NoticeResponse.model_validate(new_notice)
    res.space_name = new_notice.space.name
    res.space_type = new_notice.space.type
    res.is_expired = bool(new_notice.expires_at and new_notice.expires_at <= now)
    return res

@router.put("/notices/{notice_id}", response_model=NoticeResponse)
def update_notice(
    notice_id: int,
    notice_in: NoticeUpdate,
    current_user: User = Depends(require_space_manager),
    db: Session = Depends(get_db)
):
    notice = db.query(Notice).filter(Notice.id == notice_id).first()
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    # Strict space ownership check for Space Managers
    if current_user.role != UserRole.SUPER_ADMIN and notice.space_id != current_user.space_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: You cannot modify notices from another Space"
        )

    update_data = notice_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(notice, field, value)

    notice.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.add(AuditEvent(actor_id=current_user.id,action="notice."+__import__("sys")._getframe().f_code.co_name,target=str(target_space_id if "target_space_id" in locals() else notice.id)))
    db.commit()
    db.refresh(notice)

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    res = NoticeResponse.model_validate(notice)
    res.space_name = notice.space.name
    res.space_type = notice.space.type
    res.is_expired = bool(notice.expires_at and notice.expires_at <= now)
    return res

@router.delete("/notices/{notice_id}", status_code=status.HTTP_200_OK)
def delete_notice(
    notice_id: int,
    current_user: User = Depends(require_space_manager),
    db: Session = Depends(get_db)
):
    notice = db.query(Notice).filter(Notice.id == notice_id).first()
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    # Strict space ownership check
    if current_user.role != UserRole.SUPER_ADMIN and notice.space_id != current_user.space_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: You cannot delete notices from another Space"
        )

    notice.is_hidden = True
    db.add(AuditEvent(actor_id=current_user.id,action="notice."+__import__("sys")._getframe().f_code.co_name,target=str(target_space_id if "target_space_id" in locals() else notice.id)))
    db.commit()
    return {"message": "Notice archived successfully", "id": notice_id}
