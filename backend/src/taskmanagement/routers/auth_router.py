from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from taskmanagement.core.dependencies import get_current_user, get_verified_user

from taskmanagement.database.database import get_db
from taskmanagement.schemas.auth import (
    LoginRequest,
    TokenResponse,
    PasswordChangeRequest
)
from taskmanagement.services.auth_service import AuthService

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/login", response_model=TokenResponse)
def login(login_data: LoginRequest,db: Session = Depends(get_db)):
    return AuthService.login(db, login_data)


@router.post("/change-password")
def change_password(
    password_data: PasswordChangeRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    AuthService.change_password(
        db,
        current_user.employee_id,
        password_data
    )

    return {
        "message": "Password updated successfully"
    }
