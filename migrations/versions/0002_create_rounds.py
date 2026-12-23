"""Store active game rounds in MySQL so state is not tied to one process.

Revision ID: 0002_create_rounds
Revises: 0001_create_users_scores
Create Date: 2026-12-23
"""

from alembic import op

revision = "0002_create_rounds"
down_revision = "0001_create_users_scores"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS rounds (
            id CHAR(36) NOT NULL,
            game VARCHAR(32) NOT NULL,
            difficulty INT NOT NULL,
            secret_json TEXT NOT NULL,
            status VARCHAR(16) NOT NULL,
            sequence_shown TINYINT NOT NULL DEFAULT 0,
            points_awarded INT NOT NULL DEFAULT 0,
            PRIMARY KEY (id)
        )
        """
    )


def downgrade():
    op.execute("DROP TABLE IF EXISTS rounds")
