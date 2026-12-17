from taskmanagement.repositories.group_repository import GroupRepository
from taskmanagement.repositories.user_repository import UserRepository
from sqlalchemy.orm import Session
from fastapi import HTTPException,status
from taskmanagement.schemas.user import UserCreate, UserRoleUpdate, UserUpdate
from taskmanagement.models.user import User, UserRole
from taskmanagement.core.id_generator import generate_employee_id
from taskmanagement.core.password_generator import generate_temporary_password
from taskmanagement.core.security import hash_password


class UserService:

    @staticmethod
    def create_user(db:Session,user : UserCreate):
        if UserRepository.get_by_email(db,user.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail= "Email aleady registered"
            )

        if user.role is UserRole.ADMIN and user.group_id:
            raise HTTPException(        
                status_code= status.HTTP_403_FORBIDDEN,
                detail="Admin should not be tagged under any group"
            )

        if user.role in [UserRole.GROUP_OWNER, UserRole.STAFF] and user.group_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail = "Group id is mandatory"
            )    

        if user.group_id is not None:
            if not GroupRepository.get_by_group_id(db, user.group_id):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Group not found"
                )
        
        temporary_password = generate_temporary_password()
        new_user = User(
                employee_id = generate_employee_id(db),
                full_name = user.full_name,
                email= user.email,            
                password_hash= hash_password(temporary_password),
                role= user.role,            
                is_active= True,            
                must_change_password= True,
                group_id = user.group_id 
        )

        created_user = UserRepository.create(db, new_user)

        return {
            "employee_id": created_user.employee_id,
            "full_name": created_user.full_name,
            "email": created_user.email,
            "role": created_user.role,
            "is_active": created_user.is_active,
            "must_change_password": created_user.must_change_password,
            "temporary_password": temporary_password
        }
        
    @staticmethod
    def get_all_users(db: Session):
        return UserRepository.get_all_users(db)


    @staticmethod
    def get_users_by_group(db: Session, group_id: str, current_user: User):

        if current_user.role is UserRole.ADMIN:
            return UserRepository.get_users_by_group(db, group_id)

        elif current_user.role is UserRole.GROUP_OWNER and current_user.group_id == group_id:
            return UserRepository.get_users_by_group(db, group_id)
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot access users from this group"
            )

    @staticmethod
    def update_user(db: Session, user: UserUpdate, employee_id: str):

        user_db = UserRepository.get_by_employee_id(db, employee_id)

        if user_db is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Check duplicate email only if email is provided
        if user.email is not None:
            existing_user = UserRepository.get_by_email(db, user.email)

            if existing_user and existing_user.employee_id != employee_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Email already registered"
                )

        update_data = user.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(user_db, key, value)

        return UserRepository.update(db, user_db)

    @staticmethod
    def update_role(db:Session,user:UserRoleUpdate,employee_id:str):
        user_db = UserRepository.get_by_employee_id(db,employee_id)

        if user_db is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail= "User not found"
            )

        if user.role is UserRole.ADMIN:
            user_db.group_id = None

        elif user_db.group_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User must belong to a group"
            )

        user_db.role = user.role

        return UserRepository.update(db,user_db)

    @staticmethod
    def deactivate(db: Session, employee_id: str, current_user: User):

        user_db = UserRepository.get_by_employee_id(db, employee_id)

        if user_db is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        if user_db.employee_id == current_user.employee_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot deactivate your own account"
            )

        UserRepository.deactivate(db, user_db)

        return {"status": "User deactivated successfully"}