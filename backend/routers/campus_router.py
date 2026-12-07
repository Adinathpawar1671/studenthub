import re, uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Query, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import or_, cast, String
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from backend.database import get_db
from backend.config import settings
from backend.auth import get_current_user, require_space_manager, require_super_admin, get_password_hash
from backend.models import User, UserRole, Space, SpaceType, CampusListing, CampusFile, CampusRequest, CampusSave, AuditEvent, get_utc_now
from backend.routers.auth_router import limit_login
router = APIRouter(prefix="/api/campus", tags=["Campus services"])
# Field names are shared with the browser; numbers and dates are validated below.
RULES = {
 "lost": (["item_category","location","date"], ["Lost","Found","Claimed","Returned"], ["LOST_AND_FOUND"]),
 "housing": (["rent","deposit","address","housing_type","occupancy","facilities","distance"], ["Available","Occupied"], ["ACCOMMODATION"]),
 "events": (["start","end","venue","deadline","fee","organizer"], ["Scheduled","Cancelled"], ["EVENTS"]),
 "jobs": (["company","skills","salary","deadline","location","work_mode","job_type","apply_url"], ["Open","Closed"], ["OPPORTUNITIES"]),
 "materials": (["department","course","semester","subject","material_type"], ["Available"], ["ACADEMIC","DEPARTMENT"]),
 "academic": (["department","semester","academic_type","deadline"], ["Active","Archived"], ["COLLEGE","DEPARTMENT","ACADEMIC"]),
 "market": (["price","condition","item_category","negotiable"], ["Available","Sold"], ["GENERAL","STUDENT_COMMUNITY"]),
 "community": (["coordinator","activities"], ["Active"], ["STUDENT_COMMUNITY","EVENTS"]),
}
OPTIONAL = {"map_url","registration_url","join_url","contact","important"}
CHOICES = {"housing_type": ["PG","Hostel","Flat","Shared room"],"occupancy":["Boys","Girls","Co-ed"],"work_mode":["Remote","Hybrid","On-site"],"job_type":["Full-time","Part-time","Internship"],"condition":["New","Used"],"negotiable":["Yes","No"],"material_type":["Notes","Question paper","Reference"],"academic_type":["Exam","Assignment","Practical","General"],"important":["Yes","No"]}
def fail(message, code=400): raise HTTPException(code, message)
def active_user(user=Depends(get_current_user)):
    if user.must_change_password: fail("Change your password first",403)
    return user
def owns_space(user, space_id): return user.role == UserRole.SUPER_ADMIN or (user.role == UserRole.SPACE_MANAGER and user.space_id == space_id)
def public_query(db):
    return db.query(CampusListing).join(Space, Space.id==CampusListing.space_id).filter(Space.is_active==True, CampusListing.moderation=="approved",CampusListing.status!="Archived",or_(CampusListing.expires_at==None,CampusListing.expires_at>get_utc_now()))
def get_listing(db,id):
    row=db.get(CampusListing,id)
    if not row: fail("Listing not found",404)
    return row
def serialize(row, private=False):
    details=dict(row.details)
    if not private: details.pop("contact",None)
    return dict(id=row.id,space_id=row.space_id,kind=row.kind,title=row.title,description=row.description,details=details,files=row.files,status=row.status,moderation=row.moderation,reason=row.reason if private else "",created_at=row.created_at,updated_at=row.updated_at,expires_at=row.expires_at,demo=row.demo)
class Registration(BaseModel):
    username: str=Field(pattern=r"^[a-zA-Z0-9_.-]{3,50}$")
    password: str=Field(min_length=12,max_length=72)
    full_name: str=Field(min_length=2,max_length=100)
    email: str=Field(pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$",max_length=254)
@router.post("/register",status_code=201)
def register(data:Registration,request:Request,db:Session=Depends(get_db)):
    limit_login("registration:"+ (request.client.host if request.client else "unknown"))
    if len(data.password.encode())>72: fail("Password exceeds 72 bytes")
    if db.query(User).filter(or_(User.username==data.username,User.email==data.email.lower())).first(): fail("Account already exists",409)
    user=User(username=data.username,password_hash=get_password_hash(data.password),full_name=data.full_name,email=data.email.lower(),role=UserRole.STUDENT,is_active=False)
    db.add(user)
    try: db.commit()
    except IntegrityError: db.rollback(); fail("Account already exists",409)
    return {"message":"Registration submitted. College administrator must verify and activate your account."}
@router.get("/students")
def students(admin=Depends(require_super_admin),db:Session=Depends(get_db)):
    return [{"id":u.id,"username":u.username,"full_name":u.full_name,"email":u.email,"active":u.is_active} for u in db.query(User).filter(User.role==UserRole.STUDENT).order_by(User.id.desc()).limit(500)]
class Activation(BaseModel): active:bool
@router.patch("/students/{id}")
def activate(id:int,data:Activation,admin=Depends(require_super_admin),db:Session=Depends(get_db)):
    u=db.get(User,id)
    if not u or u.role!=UserRole.STUDENT: fail("Student not found",404)
    u.is_active=data.active; u.session_version+=1
    db.add(AuditEvent(actor_id=admin.id,action="student.activation",target=str(id))); db.commit()
    return {"active":u.is_active}
@router.get("/spaces/{kind}")
def spaces(kind:str,db:Session=Depends(get_db)):
    if kind not in RULES: fail("Unknown category",404)
    return [{"id":s.id,"name":s.name} for s in db.query(Space).filter(Space.is_active==True,Space.type.in_(RULES[kind][2])).all()]
class ListingIn(BaseModel):
    kind:str
    space_id:int
    title:str=Field(min_length=3,max_length=160)
    description:str=Field(min_length=10,max_length=5000)
    details:dict[str,str]
    files:list[str]=Field(default_factory=list,max_length=6)
    status:str
    expires_at:datetime|None=None
def validate(data,db,user,old=None):
    if data.kind not in RULES: fail("Unknown category")
    fields,statuses,types=RULES[data.kind]
    if data.status not in statuses: fail("Invalid status")
    space=db.get(Space,data.space_id)
    if not space or not space.is_active or space.type.value not in types: fail("Invalid space")
    if user.role!=UserRole.STUDENT and not owns_space(user,data.space_id): fail("Wrong space",403)
    if user.role==UserRole.STUDENT and data.kind in ("academic","events","jobs","community"): fail("Official notices require a manager",403)
    if set(data.details)-set(fields)-OPTIONAL or any(not data.details.get(k,"").strip() for k in fields): fail("Missing or invalid category fields")
    for k,v in data.details.items():
        if len(v)>1000: fail("Field too long")
        if k in CHOICES and v and v not in CHOICES[k]: fail("Invalid "+k)
        if k in ("rent","deposit","distance","fee","price"):
            try:
                n=float(v)
                if not 0<=n<=10000000: raise ValueError()
            except ValueError: fail("Invalid "+k)
        if k in ("date","start","end","deadline"):
            try: datetime.fromisoformat(v)
            except ValueError: fail("Invalid "+k)
        if k.endswith("_url") and v:
            p=urlsplit(v)
            if p.scheme!="https" or not p.hostname or p.username or p.password: fail("Use an HTTPS link")
    if data.kind=="events" and (datetime.fromisoformat(data.details["end"]).replace(tzinfo=None)<datetime.fromisoformat(data.details["start"]).replace(tzinfo=None) or datetime.fromisoformat(data.details["deadline"]).date()>datetime.fromisoformat(data.details["start"]).date()): fail("Invalid event dates")
    if len(set(data.files))!=len(data.files): fail("Duplicate files")
    for name in data.files:
        f=db.get(CampusFile,name)
        if not f or (f.owner_id!=user.id and not (old and name in old.files)): fail("Invalid file",403)
        if data.kind in ("lost","housing","market") and name.endswith(".pdf"): fail("Images only")
    if data.expires_at and data.expires_at.tzinfo: data.expires_at=data.expires_at.astimezone(timezone.utc).replace(tzinfo=None)
    if data.expires_at and data.expires_at<=get_utc_now(): fail("Expiration must be in the future")
    from datetime import timedelta
    if data.kind in ("housing","market") and not data.expires_at: data.expires_at=get_utc_now()+timedelta(days=30)
    if data.kind in ("jobs","academic"):
        deadline=datetime.fromisoformat(data.details["deadline"]).replace(tzinfo=None)
        boundary=deadline+timedelta(days=1)
        data.expires_at=min(data.expires_at,boundary) if data.expires_at else boundary
    if data.kind in ("housing","lost","market") and not data.files: fail("At least one photo is required")
    if data.kind=="materials" and not data.files: fail("Upload a study document")
@router.post("/files")
async def upload(file:UploadFile=File(...),user=Depends(active_user),db:Session=Depends(get_db)):
    ext=Path(file.filename or "").suffix.lower()
    sig={".png":b"\x89PNG\r\n\x1a\n",".jpg":b"\xff\xd8\xff",".jpeg":b"\xff\xd8\xff",".pdf":b"%PDF-"}
    if ext not in sig: fail("Unsupported file")
    content=await file.read(10*1024*1024+1)
    if len(content)>10*1024*1024 or not content.startswith(sig[ext]): fail("Invalid file or size exceeds 10 MB")
    if ext!=".pdf":
        from PIL import Image
        from io import BytesIO
        try:
            with Image.open(BytesIO(content)) as img:
                if img.width*img.height>20000000: fail("Image too large")
                if img.format!=("PNG" if ext==".png" else "JPEG"): fail("Invalid image format")
                img.verify()
            with Image.open(BytesIO(content)) as img:
                out=BytesIO()
                img.convert("RGB").save(out,format="PNG" if ext==".png" else "JPEG")
                content=out.getvalue()
        except HTTPException: raise
        except Exception: fail("Invalid image")
        if len(content)>10*1024*1024: fail("Processed image exceeds 10 MB")
    if db.query(CampusFile).filter_by(owner_id=user.id).count()>=100: fail("Upload quota reached",429)
    name=uuid.uuid4().hex+ext
    path=Path(settings.UPLOAD_DIR)/name
    path.write_bytes(content)
    try:
        db.add(CampusFile(name=name,owner_id=user.id,size=len(content))); db.commit()
    except Exception: path.unlink(missing_ok=True); raise
    return {"name":name,"size":len(content)}
@router.get("/files/{name}")
def read_file(name:str,db:Session=Depends(get_db)):
    f=db.get(CampusFile,name)
    if not f or not re.fullmatch(r"[a-f0-9]{32}\.(png|jpg|jpeg|pdf)",name): fail("Not found",404)
    if not any(name in row.files for row in public_query(db).filter(cast(CampusListing.files,String).contains(name)).all()): fail("Not found",404)
    path=Path(settings.UPLOAD_DIR)/name
    if not path.is_file(): fail("Not found",404)
    return FileResponse(path,filename=name,content_disposition_type="inline",headers={"Cache-Control":"no-store","Content-Security-Policy":"sandbox"})
@router.get("/listings")
def listings(kind:str|None=None,q:str="",space_id:int|None=None,page:int=Query(1,ge=1),sort:str="newest",status:str="",max_price:float|None=None,field:str="",value:str="",date_from:str="",date_to:str="",db:Session=Depends(get_db)):
    query=public_query(db)
    if kind: query=query.filter(CampusListing.kind==kind)
    if space_id: query=query.filter(CampusListing.space_id==space_id)
    if q: query=query.filter(or_(CampusListing.title.ilike("%"+q[:100]+"%"),CampusListing.description.ilike("%"+q[:100]+"%"),cast(CampusListing.details,String).ilike("%"+q[:100]+"%")))
    if status in ("Upcoming","Ongoing","Completed") and kind=="events":
        from datetime import timedelta
        now=(get_utc_now()+timedelta(hours=5,minutes=30)).isoformat(timespec="minutes")
        query=query.filter(CampusListing.status=="Scheduled")
        if status=="Upcoming": query=query.filter(CampusListing.details["start"].as_string()>now)
        elif status=="Completed": query=query.filter(CampusListing.details["end"].as_string()<now)
        else: query=query.filter(CampusListing.details["start"].as_string()<=now,CampusListing.details["end"].as_string()>=now)
    elif status: query=query.filter(CampusListing.status==status)
    if field and value:
        if field not in {k for rule in RULES.values() for k in rule[0]}: fail("Invalid filter")
        query=query.filter(CampusListing.details[field].as_string()==value[:100])
    for date,op in ((date_from,"from"),(date_to,"to")):
        if date:
            try: dt=datetime.fromisoformat(date).replace(tzinfo=None)
            except ValueError: fail("Invalid date")
            if op=="from": query=query.filter(CampusListing.created_at>=dt)
            else:
                from datetime import timedelta
                query=query.filter(CampusListing.created_at<dt+timedelta(days=1))
    if max_price is not None:
        if kind not in ("housing","market"): fail("Price filter requires housing or market")
        key="rent" if kind=="housing" else "price"
        from sqlalchemy import Float
        query=query.filter(cast(CampusListing.details[key].as_string(),Float)<=max_price)
    total=query.count()
    rows=query.order_by((CampusListing.details["important"].as_string()=="Yes").desc().nullslast(),CampusListing.created_at.asc() if sort=="oldest" else CampusListing.created_at.desc(),CampusListing.id.desc()).offset((page-1)*20).limit(20).all()
    return {"items":[serialize(r) for r in rows],"total":total}
@router.get("/listings/{id}")
def detail(id:int,db:Session=Depends(get_db)):
    r=public_query(db).filter(CampusListing.id==id).first()
    if not r: fail("Listing not found",404)
    result=serialize(r)
    result["file_sizes"]={f.name:f.size for f in db.query(CampusFile).filter(CampusFile.name.in_(r.files)).all()}
    return result
@router.post("/listings",status_code=201)
def create(data:ListingIn,user=Depends(active_user),db:Session=Depends(get_db)):
    validate(data,db,user)
    if user.role==UserRole.STUDENT and data.kind=="lost" and data.status not in ("Lost","Found"): fail("Invalid initial status")
    if user.role==UserRole.STUDENT and db.query(CampusListing).filter_by(owner_id=user.id,moderation="pending").count()>=10: fail("Too many pending submissions",429)
    row=CampusListing(**data.model_dump(),owner_id=user.id,moderation="pending" if user.role==UserRole.STUDENT else "approved")
    db.add(row); db.commit(); db.refresh(row); return serialize(row,True)
@router.get("/mine")
def mine(user=Depends(active_user),db:Session=Depends(get_db)):
    return [serialize(r,True) for r in db.query(CampusListing).filter_by(owner_id=user.id).order_by(CampusListing.id.desc()).limit(500)]
@router.put("/listings/{id}")
def edit(id:int,data:ListingIn,user=Depends(active_user),db:Session=Depends(get_db)):
    r=get_listing(db,id)
    if user.role==UserRole.STUDENT and r.kind=="lost" and (r.status in ("Claimed","Returned") or data.status not in ("Lost","Found")): fail("Claim and return statuses require a manager",403)
    if not (r.owner_id==user.id or owns_space(user,r.space_id)): fail("Forbidden",403)
    if data.kind!=r.kind or data.space_id!=r.space_id: fail("Category and space cannot change")
    validate(data,db,user,r)
    for k,v in data.model_dump().items(): setattr(r,k,v)
    if user.role==UserRole.STUDENT: r.moderation="pending"
    db.commit(); return serialize(r,True)
@router.get("/review")
def review(user=Depends(require_space_manager),db:Session=Depends(get_db)):
    q=db.query(CampusListing)
    if user.role!=UserRole.SUPER_ADMIN: q=q.filter_by(space_id=user.space_id)
    return [serialize(r,True) for r in q.order_by(CampusListing.id.desc()).limit(500)]
class Review(BaseModel):
    decision:str
    reason:str=Field(default="",max_length=1000)
@router.patch("/review/{id}")
def moderate(id:int,data:Review,user=Depends(require_space_manager),db:Session=Depends(get_db)):
    r=get_listing(db,id)
    if not owns_space(user,r.space_id): fail("Wrong space",403)
    if data.decision not in ("approved","rejected","archived","draft") or (data.decision=="rejected" and not data.reason.strip()): fail("Invalid decision")
    r.moderation=data.decision; r.reason=data.reason
    db.add(AuditEvent(actor_id=user.id,action="campus."+data.decision,target=str(id))); db.commit()
    return serialize(r,True)
class RequestIn(BaseModel):
    kind:str
    message:str=Field(min_length=5,max_length=1000)
@router.post("/listings/{id}/requests")
def submit_request(id:int,data:RequestIn,user=Depends(active_user),db:Session=Depends(get_db)):
    r=public_query(db).filter(CampusListing.id==id).first()
    if not r: fail("Listing not found",404)
    if db.query(CampusRequest).filter_by(user_id=user.id,status="pending").count()>=20: fail("Too many pending requests",429)
    if data.kind not in ("claim","report","contact") or (data.kind=="claim" and (r.kind!="lost" or r.status!="Found")): fail("Invalid request")
    if r.owner_id==user.id: fail("Cannot request your own listing")
    if db.query(CampusRequest).filter_by(listing_id=id,user_id=user.id,kind=data.kind,status="pending").first(): fail("Request already pending",409)
    db.add(CampusRequest(listing_id=id,user_id=user.id,**data.model_dump())); db.commit(); return {"message":"Submitted to manager"}
@router.get("/requests")
def requests(user=Depends(active_user),db:Session=Depends(get_db)):
    q=db.query(CampusRequest,CampusListing).join(CampusListing,CampusRequest.listing_id==CampusListing.id)
    if user.role==UserRole.STUDENT: q=q.filter(CampusRequest.user_id==user.id)
    elif user.role==UserRole.SPACE_MANAGER: q=q.filter(CampusListing.space_id==user.space_id)
    return [{"id":r.id,"listing_id":r.listing_id,"title":l.title,"kind":r.kind,"message":r.message,"status":r.status,"contact":l.details.get("contact") if r.kind=="contact" and r.status=="approved" and (r.user_id==user.id or owns_space(user,l.space_id)) else None} for r,l in q.order_by(CampusRequest.id.desc()).limit(500)]
@router.patch("/requests/{id}")
def resolve(id:int,data:Review,user=Depends(require_space_manager),db:Session=Depends(get_db)):
    r=db.query(CampusRequest).filter_by(id=id).with_for_update().first()
    if not r: fail("Not found",404)
    l=db.query(CampusListing).filter_by(id=r.listing_id).with_for_update().first()
    if not l: fail("Listing not found",404)
    if not owns_space(user,l.space_id): fail("Forbidden",403)
    if r.status!="pending" or data.decision not in ("approved","rejected"): fail("Invalid decision")
    if data.decision=="approved" and r.kind=="claim":
        if l.status!="Found": fail("Item already claimed")
        l.status="Claimed"
    r.status=data.decision; db.add(AuditEvent(actor_id=user.id,action="campus.request."+data.decision,target=str(id))); db.commit(); return {"status":r.status}
@router.get("/saved")
def saved(user=Depends(active_user),db:Session=Depends(get_db)):
    return [serialize(r) for r in public_query(db).join(CampusSave,CampusSave.listing_id==CampusListing.id).filter(CampusSave.user_id==user.id).all()]
@router.put("/saved/{id}")
def save(id:int,user=Depends(active_user),db:Session=Depends(get_db)):
    if not public_query(db).filter(CampusListing.id==id).first(): fail("Not found",404)
    if not db.get(CampusSave,(user.id,id)): db.add(CampusSave(user_id=user.id,listing_id=id)); db.commit()
    return {"saved":True}
@router.delete("/saved/{id}")
def unsave(id:int,user=Depends(active_user),db:Session=Depends(get_db)):
    r=db.get(CampusSave,(user.id,id))
    if r: db.delete(r); db.commit()
    return {"saved":False}
@router.get("/profile")
def profile(user=Depends(active_user)):
    return {"full_name":user.full_name,"email":user.email,"username":user.username}
class Profile(BaseModel): full_name:str=Field(min_length=2,max_length=100)
@router.patch("/profile")
def update_profile(data:Profile,user=Depends(active_user),db:Session=Depends(get_db)):
    user.full_name=data.full_name; db.commit(); return profile(user)
@router.get("/audit")
def audit(user=Depends(require_space_manager),db:Session=Depends(get_db)):
    q=db.query(AuditEvent)
    if user.role!=UserRole.SUPER_ADMIN: q=q.filter_by(actor_id=user.id)
    return [{"action":r.action,"target":r.target,"date":r.created_at} for r in q.order_by(AuditEvent.id.desc()).limit(200)]

@router.post("/students/{id}/reset-password")
def reset_student(id:int,admin=Depends(require_super_admin),db:Session=Depends(get_db)):
    import secrets
    u=db.get(User,id)
    if not u or u.role!=UserRole.STUDENT: fail("Student not found",404)
    password=secrets.token_urlsafe(24)
    u.password_hash=get_password_hash(password);u.must_change_password=True;u.session_version+=1
    db.add(AuditEvent(actor_id=admin.id,action="student.password_reset",target=str(id)))
    db.commit()
    return {"temporary_password":password}
@router.get("/private-files/{name}")
def private_file(name:str,user=Depends(active_user),db:Session=Depends(get_db)):
    f=db.get(CampusFile,name)
    if not f or not re.fullmatch(r"[a-f0-9]{32}\.(png|jpg|jpeg|pdf)",name): fail("Not found",404)
    if f.owner_id!=user.id and not any(name in r.files and owns_space(user,r.space_id) for r in db.query(CampusListing).filter(cast(CampusListing.files,String).contains(name)).all()): fail("Forbidden",403)
    path=Path(settings.UPLOAD_DIR)/name
    if not path.is_file(): fail("Not found",404)
    return FileResponse(path,filename=name,content_disposition_type="inline",headers={"Cache-Control":"no-store","Content-Security-Policy":"sandbox"})

@router.get("/notice-saves")
def notice_saves(user=Depends(active_user),db:Session=Depends(get_db)):
    from backend.models import NoticeSave, Notice
    return [n for (n,) in db.query(NoticeSave.notice_id).join(Notice).join(Space).filter(NoticeSave.user_id==user.id,Notice.is_hidden==False,Space.is_active==True).all()]
@router.put("/notice-saves/{id}")
def add_notice_save(id:int,user=Depends(active_user),db:Session=Depends(get_db)):
    from backend.models import NoticeSave, Notice
    if not db.query(Notice).join(Space).filter(Notice.id==id,Notice.is_hidden==False,Space.is_active==True).first(): fail("Notice not found",404)
    if not db.get(NoticeSave,(user.id,id)): db.add(NoticeSave(user_id=user.id,notice_id=id));db.commit()
    return {"saved":True}
@router.delete("/notice-saves/{id}")
def remove_notice_save(id:int,user=Depends(active_user),db:Session=Depends(get_db)):
    from backend.models import NoticeSave
    r=db.get(NoticeSave,(user.id,id))
    if r: db.delete(r);db.commit()
    return {"saved":False}
