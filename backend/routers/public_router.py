from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import or_, and_, func

from backend.database import get_db
from backend.models import Space, Notice, User, SpaceType, NoticeCategory
from backend.schemas import SpaceResponse, NoticeResponse, ManagerDirectoryItem

router = APIRouter(prefix="/api", tags=["Public Board"])

@router.get("/spaces", response_model=List[SpaceResponse])
def get_spaces(
    type: Optional[SpaceType] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Space).options(selectinload(Space.managers)).filter(Space.is_active == True)
    if type:
        query = query.filter(Space.type == type)
    spaces = query.order_by(Space.name.asc()).all()
    
    result = []
    for s in spaces:
        res = SpaceResponse.model_validate(s)
        mgr = next((u for u in s.managers if u.is_active), None)
        if mgr:
            res.manager_name = mgr.full_name or f"{s.name} Representative"
            res.manager_username = None
            res.manager_email = mgr.email or ""
            res.manager_office = mgr.office_location or "Department Office"
            res.manager_bio = mgr.bio
        result.append(res)
    return result

@router.get("/spaces/{space_id}", response_model=SpaceResponse)
def get_space_by_id(space_id: int, db: Session = Depends(get_db)):
    space = db.query(Space).filter(Space.id == space_id, Space.is_active == True).first()
    if not space:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Space not found or inactive")
    
    res = SpaceResponse.model_validate(space)
    mgr = db.query(User).filter(User.space_id == space.id, User.is_active == True).first()
    if mgr:
        res.manager_name = mgr.full_name or f"{space.name} Representative"
        res.manager_username = None
        res.manager_email = mgr.email or ""
        res.manager_office = mgr.office_location or "Department Office"
        res.manager_bio = mgr.bio
    else:
        res.manager_name = f"{space.name} Coordinator"
        res.manager_username = None
        res.manager_email = None
        res.manager_office = "Central Campus Office"
        res.manager_bio = f"General administration desk for {space.name}."
    return res

@router.get("/managers/directory", response_model=List[ManagerDirectoryItem])
def get_managers_directory(db: Session = Depends(get_db)):
    """Public directory of all Space Managers with contact details and bio for student outreach."""
    spaces = db.query(Space).options(selectinload(Space.managers)).filter(Space.is_active == True).order_by(Space.name.asc()).all()
    directory = []
    counts = dict(db.query(Notice.space_id, func.count(Notice.id)).filter(Notice.is_hidden == False).group_by(Notice.space_id).all())

    for s in spaces:
        mgr = next((u for u in s.managers if u.is_active), None)
        notices_count = counts.get(s.id, 0)

        if mgr:
            mgr_name = mgr.full_name or f"{s.name} Representative"
            mgr_username = ""
            email = mgr.email or ""
            office = mgr.office_location or f"{s.name} Office"
            bio = mgr.bio or f"Official representative responsible for verified {s.name} announcements, updates, and notice board management."
        else:
            mgr_name = f"{s.name} Coordinator"
            mgr_username = ""
            email = ""
            office = "Central Campus Administration"
            bio = f"General campus office overseeing {s.name}. Contact to request an official notice posting."

        directory.append(
            ManagerDirectoryItem(
                space_id=s.id,
                space_name=s.name,
                space_type=s.type,
                space_description=s.description,
                college=s.college,
                manager_name=mgr_name,
                manager_username=mgr_username,
                email=email,
                office_location=office,
                bio=bio,
                notices_count=notices_count
            )
        )
    return directory

@router.get("/spaces/{space_id}/notices", response_model=List[NoticeResponse])
def get_space_notices(
    space_id: int,
    category: Optional[NoticeCategory] = None,
    include_expired: bool = False,
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    # Verify space is active
    space = db.query(Space).filter(Space.id == space_id, Space.is_active == True).first()
    if not space:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Space not found or inactive")

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    query = db.query(Notice).filter(Notice.space_id == space_id, Notice.is_hidden == False)

    if not include_expired:
        query = query.filter(
            or_(Notice.expires_at == None, Notice.expires_at > now)
        )

    if category:
        query = query.filter(Notice.category == category)

    # Important notices appear first, then newest notices
    notices = query.order_by(Notice.is_important.desc(), Notice.created_at.desc(), Notice.id.desc()).offset((page - 1) * limit).limit(limit).all()

    # Populate response schemas with space metadata & expiry flag
    result = []
    for n in notices:
        n_dict = NoticeResponse.model_validate(n)
        n_dict.space_name = space.name
        n_dict.space_type = space.type
        n_dict.is_expired = bool(n.expires_at and n.expires_at <= now)
        result.append(n_dict)

    return result

@router.get("/notices/search", response_model=List[NoticeResponse])
def search_notices(
    q: Optional[str] = Query("", description="Search query string"),
    category: Optional[NoticeCategory] = None,
    space_id: Optional[int] = None,
    include_expired: bool = False,
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    # Base query: Only active spaces & non-hidden notices
    query = db.query(Notice).options(selectinload(Notice.space)).join(Space).filter(
        Space.is_active == True,
        Notice.is_hidden == False
    )

    if q and q.strip():
        search_pattern = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Notice.title.ilike(search_pattern),
                Notice.description.ilike(search_pattern)
            )
        )

    if not include_expired:
        query = query.filter(
            or_(Notice.expires_at == None, Notice.expires_at > now)
        )

    if category:
        query = query.filter(Notice.category == category)

    if space_id:
        query = query.filter(Notice.space_id == space_id)

    notices = query.order_by(Notice.is_important.desc(), Notice.created_at.desc(), Notice.id.desc()).offset((page - 1) * limit).limit(limit).all()

    result = []
    for n in notices:
        n_dict = NoticeResponse.model_validate(n)
        n_dict.space_name = n.space.name
        n_dict.space_type = n.space.type
        n_dict.is_expired = bool(n.expires_at and n.expires_at <= now)
        result.append(n_dict)

    return result

@router.get("/notices/{notice_id}", response_model=NoticeResponse)
def get_notice_by_id(notice_id: int, db: Session = Depends(get_db)):
    notice = db.query(Notice).filter(Notice.id == notice_id, Notice.is_hidden == False).first()
    if not notice or not notice.space.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notice not found")

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    res = NoticeResponse.model_validate(notice)
    res.space_name = notice.space.name
    res.space_type = notice.space.type
    res.is_expired = bool(notice.expires_at and notice.expires_at <= now)
    return res
