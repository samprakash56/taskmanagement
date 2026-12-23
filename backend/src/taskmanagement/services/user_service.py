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
    def create_user(db: Session, user: UserCreate):

        # 1. Check whether email already exists
        if UserRepository.get_by_email(db, user.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )

        # 2. Validate ADMIN group restriction
        if user.role == UserRole.ADMIN and user.group_id is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Admin should not be tagged under any group"
            )

        # 3. Validate mandatory group for STAFF and GROUP_OWNER
        if user.role in [UserRole.GROUP_OWNER, UserRole.STAFF]:
            if user.group_id is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Group ID is mandatory"
                )

        # 4. Verify whether the provided group exists
        if user.group_id is not None:
            group = GroupRepository.get_by_group_id(db, user.group_id)

            if group is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Group not found"
                )

        # 5. Generate temporary password
        temporary_password = generate_temporary_password()

        # 6. Create user object
        new_user = User(
            employee_id=generate_employee_id(db),
            full_name=user.full_name,
            email=user.email,
            password_hash=hash_password(temporary_password),
            role=user.role,
            is_active=True,
            must_change_password=True,
            group_id=user.group_id
        )

        # 7. Save user in database
        created_user = UserRepository.create(db, new_user)

        # 8. Return created user details
        return {
            "employee_id": created_user.employee_id,
            "full_name": created_user.full_name,
            "email": created_user.email,
            "role": created_user.role,
            "is_active": created_user.is_active,
            "must_change_password": created_user.must_change_password,
            "temporary_password": temporary_password,
            "group_id": created_user.group_id
        }

        
    
    @staticmethod
    def get_all_users(db: Session, current_user: User):

        if current_user.role == UserRole.ADMIN:
            return UserRepository.get_all_users(db)

        if current_user.role == UserRole.GROUP_OWNER:

            if current_user.group_id is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Group owner is not assigned to any group"
                )

            return UserRepository.get_users_by_group(
                db, current_user.group_id
            )

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to view users"
        )




    
    @staticmethod
    def update_user(db: Session, user: UserUpdate, employee_id: str):

        # 1. Find existing user
        user_db = UserRepository.get_by_employee_id(db, employee_id)

        if user_db is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # 2. Extract only fields provided by the client
        update_data = user.model_dump(exclude_unset=True)

        # 3. Check duplicate email
        if "email" in update_data:
            existing_user = UserRepository.get_by_email(
                db, update_data["email"]
            )

            if existing_user and existing_user.employee_id != employee_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Email already registered"
                )

        # 4. Validate group assignment if group_id is provided
        if "group_id" in update_data:

            new_group_id = update_data["group_id"]

            # ADMIN should not belong to any group
            if user_db.role == UserRole.ADMIN and new_group_id is not None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Admin should not be tagged under any group"
                )

            # STAFF and GROUP_OWNER must have a group
            if user_db.role in [UserRole.STAFF, UserRole.GROUP_OWNER]:

                if new_group_id is None:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Group ID is mandatory"
                    )

            # Verify group exists
            if new_group_id is not None:

                group = GroupRepository.get_by_group_id(
                    db, new_group_id
                )

                if group is None:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Group not found"
                    )

        # 5. Apply updates
        for key, value in update_data.items():
            setattr(user_db, key, value)

        # 6. Save changes
        return UserRepository.update(db, user_db)


    
    @staticmethod
    def update_role(db: Session,user: UserRoleUpdate,employee_id: str):

        # 1. Find existing user
        user_db = UserRepository.get_by_employee_id(
            db, employee_id
        )

        if user_db is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # 2. Validate ADMIN group restriction
        if user.role == UserRole.ADMIN:

            if user.group_id is not None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Admin should not be tagged under any group"
                )

        # 3. Validate mandatory group
        else:

            if user.group_id is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Group ID is mandatory"
                )

            # 4. Verify group exists
            group = GroupRepository.get_by_group_id(
                db, user.group_id
            )

            if group is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Group not found"
                )

        # 5. Update role and group together
        user_db.role = user.role
        user_db.group_id = user.group_id

        # 6. Save changes
        return UserRepository.update(db, user_db)



    @staticmethod
    def deactivate(db: Session, employee_id: str, current_user: User):

        # 1. Find user
        user_db = UserRepository.get_by_employee_id(
            db, employee_id
        )

        if user_db is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # 2. Prevent self-deactivation
        if user_db.employee_id == current_user.employee_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot deactivate your own account"
            )

        # 3. Check whether already inactive
        if not user_db.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is already deactivated"
            )

        # 4. Perform soft deletion
        UserRepository.deactivate(db, user_db)

        return {
            "status": "User deactivated successfully"
        }
