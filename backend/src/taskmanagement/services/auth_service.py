
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from taskmanagement.repositories.user_repository import UserRepository
from taskmanagement.schemas.auth import LoginRequest, PasswordChangeRequest
from taskmanagement.core.security import (
    verify_password,
    create_access_token,
    hash_password
)


class AuthService:

    @staticmethod
    def login(db: Session, login_data: LoginRequest):

        user = UserRepository.get_by_login_id(
            db,
            login_data.login_id.strip()
        )

        # Reject invalid credentials and inactive users
        if (
            not user
            or not user.is_active
            or not verify_password(
                login_data.password,
                user.password_hash
            )
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid login credentials"
            )

        # Generate JWT
        access_token = create_access_token(
            user.employee_id,
            user.role.value
        )

        return {
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "employee_id": user.employee_id,
                    "full_name": user.full_name,
                    "email": user.email,
                    "role": user.role.value,
                    "must_change_password": user.must_change_password
                }
            }

    @staticmethod
    def change_password(db:Session, employee_id: str,password_data: PasswordChangeRequest):

        user = UserRepository.get_by_employee_id(db,employee_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="user not found"
            )

        if not verify_password(password_data.current_password,user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Current password is incorrect"
            )

        if verify_password(password_data.new_password,user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail = "New password must be different"
            )

        user.password_hash = hash_password(password_data.new_password)
        user.must_change_password = False

        return UserRepository.update(db,user)
        