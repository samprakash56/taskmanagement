from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from taskmanagement.core.dependencies import (
    get_admin_user,
    get_admin_or_group_owner
)
from taskmanagement.schemas.user import (
    UserCreate,
    UserCreatedResponse,
    UserDeleteResponse,
    UserListResponse,
    UserRoleUpdate,
    UserUpdate
)
from taskmanagement.database.database import get_db
from taskmanagement.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=UserCreatedResponse)
def create_user(user : UserCreate, db : Session =Depends(get_db),current_user=Depends(get_admin_user)):
    return UserService.create_user(db, user)


@router.get("/",response_model=list[UserListResponse])
def get_all_users(db:Session =Depends(get_db), current_user= Depends(get_admin_user)):
    return UserService.get_all_users(db)

@router.get("/group/{group_id}",response_model=list[UserListResponse])
def get_all_users(group_id : str,db:Session =Depends(get_db), current_user= Depends(get_admin_or_group_owner)):
    return UserService.get_users_by_group(db,group_id,current_user)

@router.patch("/{employee_id}",response_model=UserListResponse)
def update_user(employee_id:str, user:UserUpdate, db:Session=Depends(get_db),current_user =Depends(get_admin_user)):
    return UserService.update_user(db,user,employee_id)

@router.put("/{employee_id}/role", response_model=UserListResponse)
def update_user_role(employee_id:str, user:UserRoleUpdate, db:Session=Depends(get_db),current_user =Depends(get_admin_user)):
    return UserService.update_role(db,user,employee_id)

@router.delete("/{employee_id}",response_model=UserDeleteResponse)
def deactive_user(employee_id:str,db:Session=Depends(get_db),current_user =Depends(get_admin_user)):
    return UserService.deactivate(db,employee_id,current_user)