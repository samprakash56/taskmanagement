
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import String, ForeignKey, PrimaryKeyConstraint
from taskmanagement.database.database import Base
#not in use
class GroupMember(Base):

    __tablename__ = "group_members"

    employee_id: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("users.employee_id"),
        nullable=False
    )

    group_id: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("groups.group_id"),
        nullable=False
    )

    __table_args__ = (
        PrimaryKeyConstraint("employee_id", "group_id"),
    )
