import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import Response
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import Notice, Space, get_utc_now
from pathlib import Path
import re

from backend.config import settings
from backend.database import engine, Base, ensure_table_columns
from backend.routers import auth_router, public_router, manager_router, admin_router, upload_router
from backend.seed import seed_database

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

# Create database tables & auto-migrate columns
if settings.ENVIRONMENT != "production":
    from alembic import command
    from alembic.config import Config
    command.upgrade(Config("alembic.ini"), "head")

# Auto-seed database if empty
if settings.DEMO_SEED:
    seed_database()
    from backend.campus_seed import seed_campus
    seed_campus()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Master REST API for StudentHub Digital Notice Board Platform V1",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static directory for notice attachments
@app.get("/static/uploads/{filename}")
def public_attachment(filename: str, db: Session = Depends(get_db)):
    from fastapi.responses import FileResponse
    if not re.fullmatch(r"[a-f0-9]{32}\.(pdf|jpg|jpeg|png)", filename):
        raise HTTPException(404, "File not found")
    notice = db.query(Notice).join(Space).filter(Notice.attachment_url == f"/static/uploads/{filename}", Notice.is_hidden == False, Space.is_active == True, (Notice.expires_at == None) | (Notice.expires_at > get_utc_now())).first()
    path = Path(settings.UPLOAD_DIR) / filename
    if not notice or not path.is_file():
        raise HTTPException(404, "File not found")
    return FileResponse(path, filename=filename, headers={"X-Content-Type-Options": "nosniff"})

@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

# Register Routers
app.include_router(auth_router.router)
app.include_router(public_router.router)
app.include_router(manager_router.router)
app.include_router(admin_router.router)
app.include_router(upload_router.router)
from backend.routers import request_router
app.include_router(request_router.router)
from backend.routers import campus_router
app.include_router(campus_router.router)

from fastapi.responses import FileResponse

@app.get("/health", tags=["System"])
def health_check():
    from sqlalchemy import text
    from fastapi import HTTPException
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(503, "Database unavailable")
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": "1.0.0"
    }

# Mount and serve built frontend SPA if frontend/dist exists
frontend_dist = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "dist")
if os.path.exists(frontend_dist):
    assets_dir = os.path.join(frontend_dist, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str):
        if full_path.startswith("api") or full_path.startswith("static") or full_path in ("docs", "redoc", "openapi.json"):
            from fastapi.exceptions import HTTPException
            raise HTTPException(status_code=404, detail="Not Found")
        
        file_path = os.path.join(frontend_dist, full_path)
        if os.path.commonpath([os.path.realpath(frontend_dist), os.path.realpath(file_path)]) != os.path.realpath(frontend_dist):
            from fastapi import HTTPException
            raise HTTPException(404, "Not Found")
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dist, "index.html"))
