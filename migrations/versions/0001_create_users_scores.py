"""Create users_scores inside the games schema.

Revision ID: 0001_create_users_scores
Revises:
Create Date: 2026-12-23
"""

from alembic import op

revision = "0001_create_users_scores"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS users_scores (
            id INT NOT NULL,
            score INT NOT NULL,
            PRIMARY KEY (id)
        )
        """
    )


def downgrade():
    op.execute("DROP TABLE IF EXISTS users_scores")
