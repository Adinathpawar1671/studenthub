from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import SpaceRequest, AuditEvent, Space, User
from backend.auth import require_super_admin
from backend.routers.auth_router import limit_login
from fastapi import Request
router = APIRouter(prefix="/api", tags=["Space requests"])
class RequestData(BaseModel):
    name: str = Field(min_length=3,max_length=100)
    description: str = Field(min_length=10,max_length=3000)
    email: str = Field(pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$", max_length=254)
class Decision(BaseModel):
    status: Literal["approved","rejected"]
@router.post("/space-requests",status_code=201)
def submit(data: RequestData, request: Request, db: Session=Depends(get_db)):
    limit_login("request:"+(request.client.host if request.client else "unknown"))
    item=SpaceRequest(**data.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return {"id":item.id,"status":item.status}
@router.get("/admin/space-requests")
def get_requests(admin: User=Depends(require_super_admin),db: Session=Depends(get_db)):
    return db.query(SpaceRequest).order_by(SpaceRequest.id.desc()).limit(200).all()
@router.put("/admin/space-requests/{request_id}")
def decide(request_id:int,data:Decision,admin:User=Depends(require_super_admin),db:Session=Depends(get_db)):
    item=db.query(SpaceRequest).filter_by(id=request_id).with_for_update().first()
    if not item: raise HTTPException(404,"Request not found")
    if item.status!="pending": raise HTTPException(409,"Already reviewed")
    item.status=data.status
    if data.status=="approved":
        db.add(Space(name=item.name,description=item.description,is_active=True))
    db.add(AuditEvent(actor_id=admin.id,action="space_request."+data.status,target=str(item.id)))
    db.commit()
    return {"status":item.status}
