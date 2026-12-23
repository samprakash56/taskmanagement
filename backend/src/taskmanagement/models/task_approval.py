
from enum import Enum as PyEnum
from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    ForeignKey,
    Enum as SqlEnum
)
from sqlalchemy.orm import mapped_column, Mapped

from taskmanagement.database.database import Base


# Approval decision made by Admin
class ApprovalDecision(str, PyEnum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class TaskApproval(Base):

    __tablename__ = "task_approvals"

    # Unique database record ID
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    # Task for which the approval decision was made
    task_id: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("tasks.task_id"),
        nullable=False
    )

    # Admin who made the decision
    approved_by: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("users.employee_id"),
        nullable=False
    )

    # Final decision: APPROVED or REJECTED
    approval_status: Mapped[ApprovalDecision] = mapped_column(
        SqlEnum(ApprovalDecision, name="task_approval_status"),
        nullable=False
    )

