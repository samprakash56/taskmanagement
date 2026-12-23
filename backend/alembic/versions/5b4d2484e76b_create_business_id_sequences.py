from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '5b4d2484e76b'
down_revision: Union[str, Sequence[str], None] = '221a7fb32694'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE SEQUENCE IF NOT EXISTS employee_id_seq START WITH 2
    """)

    op.execute("""
        CREATE SEQUENCE IF NOT EXISTS group_id_seq START WITH 1
    """)

    op.execute("""
        CREATE SEQUENCE IF NOT EXISTS task_id_seq START WITH 1
    """)


def downgrade() -> None:
    op.execute("DROP SEQUENCE IF EXISTS task_id_seq")
    op.execute("DROP SEQUENCE IF EXISTS group_id_seq")
    op.execute("DROP SEQUENCE IF EXISTS employee_id_seq")