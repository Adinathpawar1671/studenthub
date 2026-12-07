"""Campus listings and student role."""
from alembic import op
from sqlalchemy import text
from backend.models import CampusListing, CampusFile, CampusRequest, CampusSave
revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None
def upgrade():
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        has_student = bind.execute(
            text(
                "SELECT 1 FROM pg_enum e JOIN pg_type t ON e.enumtypid = t.oid "
                "WHERE t.typname = 'userrole' AND e.enumlabel = 'STUDENT'"
            )
        ).first()
        if not has_student:
            with op.get_context().autocommit_block():
                op.execute("ALTER TYPE userrole ADD VALUE IF NOT EXISTS 'STUDENT'")
    for model in (CampusListing, CampusFile, CampusRequest, CampusSave):
        model.__table__.create(bind, checkfirst=True)
def downgrade():
    raise RuntimeError("Restore a backup instead.")
