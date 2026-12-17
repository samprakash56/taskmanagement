from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from taskmanagement.core.dependencies import get_admin_user
from taskmanagement.database.database import get_db
from taskmanagement.schemas.group import GroupCreate, GroupResponse
from taskmanagement.services.group_service import GroupService


router = APIRouter(
    prefix="/groups",
    tags=["Groups"],
    dependencies= [Depends(get_admin_user)]
)

@router.post("/",response_model=GroupResponse)
def create_group(group:GroupCreate,db: Session= Depends(get_db)):
    return GroupService.create_group(db,group)

@router.get("/",response_model=list[GroupResponse])
def get_all_groups(db:Session=Depends(get_db)):
    return GroupService.get_all_groups(db)