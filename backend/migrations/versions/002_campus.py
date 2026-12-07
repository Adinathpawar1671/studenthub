"""Campus listings and student role."""
from alembic import op
from backend.models import CampusListing, CampusFile, CampusRequest, CampusSave
revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None
def upgrade():
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        with op.get_context().autocommit_block():
            op.execute("ALTER TYPE userrole ADD VALUE IF NOT EXISTS 'STUDENT'")
    for model in (CampusListing, CampusFile, CampusRequest, CampusSave):
        model.__table__.create(bind, checkfirst=True)
def downgrade():
    raise RuntimeError("Restore a backup instead.")
