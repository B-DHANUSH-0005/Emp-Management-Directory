"""Force recreate tables

Revision ID: 44a2f014e300
Revises: d48d219d7154
Create Date: 2026-02-16 17:42:32.183145

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '44a2f014e300'
down_revision: Union[str, Sequence[str], None] = 'd48d219d7154'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Create departments table
    op.create_table('departments',
        sa.Column('dept_id', sa.Integer(), nullable=False),
        sa.Column('dept_name', sa.String(length=100), nullable=False),
        sa.Column('dept_salary', sa.Integer(), nullable=True, default=0),
        sa.PrimaryKeyConstraint('dept_id')
    )
    # Create employees table
    op.create_table('employees',
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('full_name', sa.String(length=100), nullable=False),
        sa.Column('job_summary', sa.Text(), nullable=True),
        sa.Column('dept_id', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['dept_id'], ['departments.dept_id']),
        sa.PrimaryKeyConstraint('employee_id')
    )
    # ### end Alembic commands ###


def downgrade() -> None:
    """Downgrade schema."""
    # Drop tables in reverse order
    op.drop_table('employees')
    op.drop_table('departments')
    # ### end Alembic commands ###