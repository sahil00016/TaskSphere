"""add task retry fields

Revision ID: 0b441a2f6b9c
Revises: 001_initial
Create Date: 2023-08-05 10:15:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid


# revision identifiers, used by Alembic.
revision = "0b441a2f6b9c"
down_revision = "001_initial"
branch_labels = None
depends_on = None


def upgrade():
    # Add RetryStrategy enum type
    retry_strategy = sa.Enum("none", "fixed", "exponential", "linear", name="retrystrategy")
    retry_strategy.create(op.get_bind())
    
    # Add RETRY and RETRYING to TaskStatus enum
    op.execute("ALTER TYPE taskstatus ADD VALUE IF NOT EXISTS 'retry'")
    op.execute("ALTER TYPE taskstatus ADD VALUE IF NOT EXISTS 'retrying'")
    
    # Add retry fields to tasks table
    op.add_column("tasks", sa.Column("retry_strategy", retry_strategy, nullable=True))
    op.add_column("tasks", sa.Column("retry_max_delay", sa.Integer(), nullable=True))
    op.add_column("tasks", sa.Column("retry_jitter", sa.Boolean(), nullable=True))
    op.add_column("tasks", sa.Column("last_attempt_time", sa.DateTime(), nullable=True))
    op.add_column("tasks", sa.Column("next_retry_time", sa.DateTime(), nullable=True))
    
    # Set default values for new fields
    op.execute("UPDATE tasks SET retry_strategy = 'exponential' WHERE retry_strategy IS NULL")
    op.execute("UPDATE tasks SET retry_max_delay = 3600 WHERE retry_max_delay IS NULL")
    op.execute("UPDATE tasks SET retry_jitter = TRUE WHERE retry_jitter IS NULL")


def downgrade():
    # Drop added columns
    op.drop_column("tasks", "next_retry_time")
    op.drop_column("tasks", "last_attempt_time")
    op.drop_column("tasks", "retry_jitter")
    op.drop_column("tasks", "retry_max_delay")
    op.drop_column("tasks", "retry_strategy")
    
    # Note: We can't remove values from enum types in PostgreSQL, so we don't try to remove
    # the 'retry' and 'retrying' values from the taskstatus enum.