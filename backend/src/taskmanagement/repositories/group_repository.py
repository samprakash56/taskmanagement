from sqlalchemy.orm import Session
from pydantic import EmailStr
from taskmanagement.models.group import Group
from sqlalchemy.exc import SQLAlchemyError

class GroupRepository:

    @staticmethod
    def get_by_group_id(db:Session , id:str):
        return db.query(Group).filter(Group.group_id == id).first()

    @staticmethod
    def get_by_group_name(db:Session, name:str):
        return db.query(Group).filter(Group.group_name == name).first()

    @staticmethod
    def get_all_group(db:Session):
        return db.query(Group).all()

    @staticmethod
    def create(db: Session, group: Group):
        try:
            db.add(group)
            db.commit()
            db.refresh(group)
        except SQLAlchemyError:
            db.rollback()
            raise
        return group

    @staticmethod
    def update(db: Session, group: Group):
        try:
            db.commit()
            db.refresh(group)
            return group
        except SQLAlchemyError:
            db.rollback()
            raise

    @staticmethod
    def delete(db: Session, group: Group):
        try:
            db.delete(group)
            db.commit()
            return True
        except SQLAlchemyError:
            db.rollback()
            raise
    