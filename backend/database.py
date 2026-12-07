import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from backend.config import settings

# Configure engine arguments based on DB type
connect_args = {}
engine_kwargs = {"pool_pre_ping": True}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
else:
    engine_kwargs["pool_recycle"] = 300

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    **engine_kwargs,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def ensure_table_columns():
    from sqlalchemy import inspect, text
    columns = {c['name'] for c in inspect(engine).get_columns('users')}
    with engine.begin() as conn:
        for name, kind in {'full_name':'VARCHAR(255)', 'email':'VARCHAR(255)', 'office_location':'VARCHAR(255)', 'bio':'TEXT', 'session_version':'INTEGER NOT NULL DEFAULT 0', 'must_change_password':'BOOLEAN NOT NULL DEFAULT FALSE'}.items():
            if name not in columns:
                conn.execute(text(f'ALTER TABLE users ADD COLUMN {name} {kind}'))
