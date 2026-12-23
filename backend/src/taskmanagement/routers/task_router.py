
from taskmanagement.services.task_service import TaskService
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from taskmanagement.database.database import get_db
from taskmanagement.core.dependencies import get_current_user

from taskmanagement.models.user import User

from taskmanagement.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskApprovalUpdate,
    TaskResponse
)




router = APIRouter(
    prefix="/tasks",
    tags=["Task Management"]
)


# Create a task
@router.post("/",response_model=TaskResponse,status_code=status.HTTP_201_CREATED)
def create_task(task_data: TaskCreate,db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    return TaskService.create_task(db,task_data,current_user)


# Get all tasks (ADMIN only)
@router.get("/",response_model=list[TaskResponse])
def get_all_tasks(db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    return TaskService.get_all_tasks(db,current_user)


# Get tasks belonging to a group
@router.get("/group/{group_id}",response_model=list[TaskResponse])
def get_tasks_by_group(group_id: str,db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    return TaskService.get_tasks_by_group(db,group_id,current_user)


# Get tasks assigned to a staff member
@router.get("/staff/{employee_id}",response_model=list[TaskResponse])
def get_tasks_by_staff(employee_id: str,db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    return TaskService.get_tasks_by_staff(db,employee_id,current_user)


# General task update
@router.patch("/{task_id}",response_model=TaskResponse)
def update_task(task_id: str,task_data: TaskUpdate,db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    return TaskService.update_task(db,task_id,task_data,current_user)


# Admin approval or rejection
@router.patch("/{task_id}/approval",response_model=TaskResponse)
def update_task_approval(task_id: str,task_data: TaskApprovalUpdate,db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    return TaskService.update_task_approval(db,task_id,task_data,current_user)
