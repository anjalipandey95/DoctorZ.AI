"""baseline: proves the migration pipeline works (no tables yet)"""

from alembic import op

revision = "0001_baseline"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "COMMENT ON SCHEMA identity IS 'Owned by identity-service. Tables arrive in M2/M3.'"
    )


def downgrade() -> None:
    op.execute("COMMENT ON SCHEMA identity IS NULL")