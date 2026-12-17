from sqlalchemy.orm import Session
from pydantic import EmailStr
from taskmanagement.models.user import User
from sqlalchemy.exc import SQLAlchemyError


class UserRepository:

    @staticmethod
    def get_by_employee_id(db:Session , id:str):
        return db.query(User).filter(User.employee_id == id).first()

    @staticmethod
    def get_by_email(db:Session, email:EmailStr):
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_all_users(db:Session):
        return db.query(User).all()

    @staticmethod
    def get_users_by_group(db:Session, group: str):
        return db.query(User).filter(User.group_id == group).all()

    @staticmethod
    def get_by_login_id(db: Session, login_id: str):
        return db.query(User).filter(
            (User.email == login_id) |
            (User.employee_id == login_id)
        ).first()
    
    @staticmethod
    def create(db: Session, user: User):
        try:
            db.add(user)
            db.commit()
            db.refresh(user)
        except SQLAlchemyError:
            db.rollback()
            raise
        return user

    @staticmethod
    def update(db: Session, user: User):
        try:
            db.commit()
            db.refresh(user)
            return user
        except SQLAlchemyError:
            db.rollback()
            raise
        
    @staticmethod
    def deactivate(db: Session, user: User):
        try:
            user.is_active = False
            db.commit()
            db.refresh(user)
            return True
        except SQLAlchemyError:
            db.rollback()
            raise
    