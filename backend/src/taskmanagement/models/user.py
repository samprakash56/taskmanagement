from enum import Enum as PyEnum
from sqlalchemy import Enum as SQLEnum
from sqlalchemy import String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import mapped_column, Mapped
from datetime import datetime, timezone
from taskmanagement.database.database import Base

class UserRole(str, PyEnum):
    ADMIN = "ADMIN"
    GROUP_OWNER = "GROUP_OWNER"
    STAFF = "STAFF"

class User(Base):
    __tablename__ ="users"

    employee_id:Mapped[str]=mapped_column(String(20),primary_key=True, nullable=False)

    full_name: Mapped[str] = mapped_column(String(150), nullable=False)

    email: Mapped[str] = mapped_column(String(150),unique=True,nullable=False,index=True)

    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    role: Mapped[UserRole] = mapped_column(SQLEnum(UserRole, name="user_role"),nullable=False)

    is_active:Mapped[bool] = mapped_column(Boolean,nullable=False,default=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda: datetime.now(timezone.utc),nullable=False)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    must_change_password: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )
    group_id: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("groups.group_id"),
        nullable=True
    )