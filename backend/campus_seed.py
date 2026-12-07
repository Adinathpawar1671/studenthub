from datetime import timedelta
from pathlib import Path
import uuid, struct, zlib
from backend.database import SessionLocal
from backend.config import settings
from backend.models import *
from backend.auth import get_password_hash

def demo_png(color, kind="lost", title="Sample item"):
    from PIL import Image, ImageDraw
    from io import BytesIO
    im=Image.new("RGB",(480,270),(235,239,243));d=ImageDraw.Draw(im)
    d.rounded_rectangle((26,24,454,246),radius=12,fill=(223,230,236))
    if kind=="housing":
        d.rectangle((35,160,445,225),fill=(190,177,160))
        d.rectangle((85,70,260,190),fill=(117,94,74))
        d.rectangle((95,100,250,180),fill=(245,245,236))
        d.rectangle((95,133,250,180),fill=color)
        d.rectangle((105,107,155,130),fill="white")
        d.rectangle((280,90,405,145),fill=(165,201,225),outline=(80,100,120),width=5)
        d.line((342,90,342,145),fill=(80,100,120),width=3)
    elif kind=="lost" or kind=="market":
        if "bottle" in title.lower():
            d.rounded_rectangle((190,54,290,184),radius=20,fill=color);d.rectangle((209,34,271,60),fill=(70,85,100))
        elif "earbuds" in title.lower():
            d.rounded_rectangle((155,70,325,177),radius=30,fill=(38,45,52));d.ellipse((188,90,235,135),fill=(180,190,200));d.ellipse((245,90,292,135),fill=(180,190,200))
        elif "calculator" in title.lower():
            d.rounded_rectangle((185,35,295,196),radius=8,fill=color);d.rectangle((200,48,280,81),fill=(190,210,195))
            for y in range(94,180,22):
                for x in range(200,280,22): d.rectangle((x,y,x+15,y+15),fill=(230,235,240))
        else:
            d.rounded_rectangle((155,55,325,190),radius=7,fill=color);d.rectangle((175,72,305,174),outline="white",width=2)
    else:
        d.rounded_rectangle((110,40,370,195),radius=10,fill=color)
        d.text((130,57),"STUDENTHUB",fill="white")
        d.text((130,105),title,fill="white")
    d.text((34,231),"DEMO ILLUSTRATION - NOT A REAL PHOTO",fill=(50,65,80))
    out=BytesIO();im.save(out,format="PNG");return out.getvalue()

def demo_pdf():
    stream=b"BT /F1 18 Tf 50 750 Td (StudentHub sample study document - DEMO) Tj ET"
    objs=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",b"<< /Length "+str(len(stream)).encode()+b" >>\nstream\n"+stream+b"\nendstream"]
    out=b"%PDF-1.4\n"; offsets=[0]
    for i,obj in enumerate(objs,1):
        offsets.append(len(out));out+=str(i).encode()+b" 0 obj\n"+obj+b"\nendobj\n"
    pos=len(out);out+=b"xref\n0 6\n0000000000 65535 f \n"+b"".join(f"{x:010d} 00000 n \n".encode() for x in offsets[1:])+f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{pos}\n%%EOF".encode()
    return out

def seed_campus(explicit_demo=False):
    if not explicit_demo and (not settings.DEMO_SEED or settings.ENVIRONMENT=="production"): return
    with SessionLocal() as db:
        admin=db.query(User).filter_by(role=UserRole.SUPER_ADMIN,is_active=True).first()
        if not admin: raise RuntimeError("Create administrator before seeding campus examples")
        if settings.ENVIRONMENT!="production" and settings.DEMO_SEED and not db.query(User).filter_by(username="demo_student").first():
            db.add(User(username="demo_student",password_hash=get_password_hash("DemoStudent123!"),role=UserRole.STUDENT,full_name="Demo Student",is_active=True,email="student@example.invalid"))
        now=get_utc_now()
        date=lambda d:(now+timedelta(days=d)).date().isoformat()
        start=date(7)+"T10:00"; end=date(7)+"T12:00"
        sets=[
        ("lost",SpaceType.LOST_AND_FOUND,["Black earbuds","Blue water bottle","Library notebook","Calculator"],lambda i:dict(item_category=["Electronics","Bottle","Stationery","Electronics"][i],location=["Library","Main gate","CS lab","Reading hall"][i],date=date(-i)),["Found","Lost","Found","Lost"]),
        ("housing",SpaceType.ACCOMMODATION,["Twin sharing PG","Hostel room","Shared flat","Single PG room"],lambda i:dict(rent=str(5500+i*1000),deposit="10000",address=["Shivajinagar, Pune","Deccan, Pune","Model Colony, Pune","FC Road, Pune"][i],housing_type=["PG","Hostel","Flat","Shared room"][i],occupancy=["Boys","Girls","Co-ed","Girls"][i],facilities="Wi-Fi, laundry",distance=str(i+1)),["Available"]*4),
        ("events",SpaceType.EVENTS,["Python workshop","Campus photography","Coding contest","Reading circle"],lambda i:dict(start=start,end=end,venue="Demo campus venue",deadline=date(5),fee="0",organizer="Demo student group"),["Scheduled"]*4),
        ("jobs",SpaceType.OPPORTUNITIES,["Python intern","Data analyst intern","Web developer","Research assistant"],lambda i:dict(company="Example employer",skills="Python, SQL",salary="Illustrative stipend",deadline=date(14),location="Pune",work_mode=["Remote","Hybrid","On-site","Remote"][i],job_type="Internship",apply_url="https://example.com"),["Open"]*4),
        ("materials",SpaceType.ACADEMIC,["DBMS notes","Python exercises","Operating systems paper","Statistics reference"],lambda i:dict(department="Computer Science",course="M.Sc. CS",semester=str(i+1),subject=["DBMS","Python","Operating Systems","Statistics"][i],material_type=["Notes","Notes","Question paper","Reference"][i]),["Available"]*4),
        ("academic",SpaceType.COLLEGE,["Exam timetable","Assignment deadline","Practical schedule","Academic circular"],lambda i:dict(department="Computer Science",semester="1",academic_type=["Exam","Assignment","Practical","General"][i],deadline=date(10),important="Yes" if i==0 else "No"),["Active"]*4),
        ("market",SpaceType.GENERAL,["Used textbook","Scientific calculator","Lab coat","Study desk"],lambda i:dict(price=str(250+i*300),condition="Used",item_category=["Books","Electronics","Stationery","Furniture"][i],negotiable="Yes"),["Available"]*4),
        ("community",SpaceType.STUDENT_COMMUNITY,["Coding circle","Literature club","Photography group","Science forum"],lambda i:dict(coordinator="Demo coordinator",activities="Sample weekly meeting"),["Active"]*4)]
        for kind,typ,titles,details,statuses in sets:
            space=db.query(Space).filter_by(type=typ).first()
            if not space:
                space=Space(name={"lost":"Campus Lost & Found","housing":"Accommodation","events":"Campus events","jobs":"Career opportunities","materials":"Study materials","academic":"Academic notices","market":"Campus marketplace","community":"Student communities"}[kind],description="StudentHub demonstration space",type=typ);db.add(space);db.flush()
            for i,title in enumerate(titles):
                if db.query(CampusListing).filter_by(kind=kind,title=title,demo=True).first(): continue
                files=[]
                for j in range(2 if kind=="housing" else 1):
                    ext=".pdf" if kind in ("materials","academic") else ".png"
                    content=demo_pdf() if ext==".pdf" else demo_png((65+i*25,95+j*35,130),kind,title)
                    name=uuid.uuid4().hex+ext
                    (Path(settings.UPLOAD_DIR)/name).write_bytes(content)
                    db.add(CampusFile(name=name,owner_id=admin.id,size=len(content)));files.append(name)
                db.add(CampusListing(space_id=space.id,owner_id=admin.id,kind=kind,title=title,description="Demonstration only. This is fictional sample data for testing, not a verified college listing.",details=details(i),files=files,status=statuses[i],moderation="approved",demo=True,expires_at=now+timedelta(days=30) if kind in ("housing","jobs","academic") else None))
        db.commit()

if __name__ == "__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--demo-listings-only",action="store_true",required=True,help="Explicitly create clearly marked fictional listings; never creates production demo accounts.")
    parser.parse_args()
    Path(settings.UPLOAD_DIR).mkdir(parents=True,exist_ok=True)
    seed_campus(explicit_demo=True)
