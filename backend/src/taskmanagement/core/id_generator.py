from sqlalchemy.orm import Session
from sqlalchemy import text

def generate_employee_id(db:Session) -> str:
    result = db.execute(text("Select nextval('employee_id_seq')"))
    next_number = result.scalar()

    return f"EMP{next_number:06d}" 
def generate_group_id(db: Session) -> str:
    result = db.execute(
        text("SELECT nextval('group_id_seq')")
    )

    next_number = result.scalar()

    return f"GRP{next_number:03d}"


def generate_task_id(db: Session) -> str:
    result = db.execute(
        text("SELECT nextval('task_id_seq')")
    )

    next_number = result.scalar()

    return f"TASK{next_number:06d}"