"""Initial StudentHub schema and legacy upgrade."""
from alembic import op
from backend.database import Base
import backend.models
from sqlalchemy import inspect, text
revision = "001"
down_revision = None
branch_labels = None
depends_on = None
def upgrade():
    bind=op.get_bind()
    Base.metadata.create_all(bind)
    columns={c["name"] for c in inspect(bind).get_columns("users")}
    for name, kind in {"full_name":"VARCHAR(255)","email":"VARCHAR(255)","office_location":"VARCHAR(255)","bio":"TEXT","session_version":"INTEGER NOT NULL DEFAULT 0","must_change_password":"BOOLEAN NOT NULL DEFAULT FALSE"}.items():
        if name not in columns:
            bind.execute(text(f"ALTER TABLE users ADD COLUMN {name} {kind}"))
def downgrade():
    raise RuntimeError("Destructive downgrade disabled; restore a verified backup.")
