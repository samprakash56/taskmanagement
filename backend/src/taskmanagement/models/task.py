from enum import Enum as PyEnum
from sqlalchemy import Enum as SqlEnum, String, ForeignKey
from sqlalchemy.orm import mapped_column, Mapped
from taskmanagement.database.database import Base

class ApprovalStatus(str, PyEnum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class TaskStatus(str, PyEnum):
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"

class Task(Base):
    __tablename__ = "tasks"

    task_id: Mapped[str] = mapped_column(String(20),primary_key=True, nullable=False)

    title: Mapped[str] = mapped_column(String(150),nullable=False)

    description: Mapped[str] = mapped_column(String(500))

    created_by: Mapped[str] = mapped_column(String(20),ForeignKey("users.employee_id"),nullable=False)
    
    group_id: Mapped[str] = mapped_column(String(20),ForeignKey("groups.group_id"),nullable=False)

    assigned_to: Mapped[str] = mapped_column(String(20),ForeignKey("users.employee_id"),nullable=False)

    approval_status: Mapped[ApprovalStatus] = mapped_column(SqlEnum(ApprovalStatus, name="approval_status"),default=ApprovalStatus.PENDING,nullable=False)

    task_status: Mapped[TaskStatus] = mapped_column(SqlEnum(TaskStatus, name="task_status"),default=TaskStatus.ASSIGNED,nullable=False)