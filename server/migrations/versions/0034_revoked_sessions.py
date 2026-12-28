"""AK-8d: 로그아웃 기록은 만료나 계정 변경으로 지우지 않는다."""
from alembic import op

revision = "0034_revoked_sessions"
down_revision = "0033_user_public_profile"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE revoked_sessions (
            session_id uuid PRIMARY KEY,
            user_id uuid NOT NULL,
            revoked_at timestamptz NOT NULL DEFAULT now()
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE revoked_sessions")
