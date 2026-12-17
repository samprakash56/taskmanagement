from sqlalchemy.orm import Session
from taskmanagement.models.group_member import GroupMember
from sqlalchemy.exc import SQLAlchemyError

class GroupMemberRepository:

    @staticmethod
    def get_members_by_group(db: Session, group_id: str):
        return db.query(GroupMember).filter(GroupMember.group_id == group_id).all()

    @staticmethod
    def get_groups_by_employee(db: Session, employee_id: str):
        return db.query(GroupMember).filter(GroupMember.employee_id == employee_id).all()

    @staticmethod
    def add_member(db: Session, membership: GroupMember):
        try:
            db.add(membership)
            db.commit()
            db.refresh(membership)
        except SQLAlchemyError:
            db.rollback()
            raise
        return membership

    @staticmethod
    def delete(db: Session, membership: GroupMember):
        try:
            db.delete(membership)
            db.commit()
            return True
        except SQLAlchemyError:
            db.rollback()
            raise
    