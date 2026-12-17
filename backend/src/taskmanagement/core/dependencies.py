
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from taskmanagement.database.database import get_db
from taskmanagement.core.security import decode_access_token
from taskmanagement.repositories.user_repository import UserRepository
from taskmanagement.models.user import UserRole

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    # Extract JWT from Authorization header
    token = credentials.credentials

    # Decode and validate JWT
    payload = decode_access_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Extract employee ID from JWT subject
    employee_id = payload.get("sub")

    if not employee_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    # Fetch the actual user from database
    user = UserRepository.get_by_employee_id(db, employee_id)

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )

    return user

def get_verified_user(current_user = Depends(get_current_user)):

    if current_user.must_change_password:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail= "You must change your password before accessing this resource"
        )

    return current_user

def get_admin_user(current_user = Depends(get_verified_user)):
    if current_user.role is not UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail= "User access denied"
        )
    return current_user

def get_admin_or_group_owner(current_user = Depends(get_verified_user)):
    if current_user.role not in [UserRole.ADMIN,UserRole.GROUP_OWNER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail= "User access denied"
        )
    return current_user