from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import String
from taskmanagement.database.database import Base

class Group(Base):

    __tablename__ = "groups"

    group_id: Mapped[str] = mapped_column(String(20),primary_key=True,nullable=False)

    group_name: Mapped[str] = mapped_column(String(150),unique=True, nullable=False)