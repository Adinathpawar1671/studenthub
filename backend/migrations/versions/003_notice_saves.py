"""Account-synchronized notice bookmarks."""
from alembic import op
from backend.models import NoticeSave
revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None
def upgrade():
    NoticeSave.__table__.create(op.get_bind(),checkfirst=True)
def downgrade():
    raise RuntimeError("Restore a backup instead.")
