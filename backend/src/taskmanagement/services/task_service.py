
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status

from taskmanagement.models.task import Task, ApprovalStatus, TaskStatus
from taskmanagement.models.task_approval import TaskApproval, ApprovalDecision
from taskmanagement.models.user import User, UserRole

from taskmanagement.schemas.task import TaskApprovalUpdate, TaskCreate, TaskUpdate

from taskmanagement.repositories.task_repository import TaskRepository
from taskmanagement.repositories.task_approval_repository import TaskApprovalRepository
from taskmanagement.repositories.group_repository import GroupRepository
from taskmanagement.repositories.user_repository import UserRepository

from taskmanagement.core.id_generator import generate_task_id


class TaskService:

    @staticmethod
    def create_task(db: Session, task: TaskCreate, current_user: User):

        # 1. Validate creator role
        if current_user.role not in [UserRole.ADMIN, UserRole.GROUP_OWNER]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to create tasks"
            )

        # 2. Validate group ownership
        if current_user.role == UserRole.GROUP_OWNER:

            if current_user.group_id is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Group owner is not assigned to any group"
                )

            if current_user.group_id != task.group_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You can create tasks only within your group"
                )

        # 3. Verify whether the group exists
        group = GroupRepository.get_by_group_id(db, task.group_id)

        if group is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )

        # 4. Verify assigned employee
        assigned_user = UserRepository.get_by_employee_id(
            db, task.assigned_to
        )

        if assigned_user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assigned employee not found"
            )

        # 5. Validate assigned employee
        if not assigned_user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot assign task to an inactive employee"
            )

        if assigned_user.role != UserRole.STAFF:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tasks can only be assigned to STAFF members"
            )

        if assigned_user.group_id != task.group_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assigned employee does not belong to this group"
            )

        # 6. Determine approval status
        if current_user.role == UserRole.ADMIN:
            approval_status = ApprovalStatus.APPROVED
        else:
            approval_status = ApprovalStatus.PENDING

        # 7. Create task object
        new_task = Task(
            task_id=generate_task_id(db),
            title=task.title,
            description=task.description,
            created_by=current_user.employee_id,
            group_id=task.group_id,
            assigned_to=task.assigned_to,
            approval_status=approval_status,
            task_status=TaskStatus.ASSIGNED
        )

        try:
            # 8. Add task to database session
            TaskRepository.add(db, new_task)

            # 9. Create approval record
            # Admin-created tasks are immediately approved
            if current_user.role == UserRole.ADMIN:

                approval = TaskApproval(
                    task_id=new_task.task_id,
                    approved_by=current_user.employee_id,
                    approval_status=ApprovalDecision.APPROVED
                )

                TaskApprovalRepository.add(db, approval)

            # 10. Commit both inserts together
            db.commit()

            # 11. Refresh task details
            db.refresh(new_task)

        except SQLAlchemyError:
            db.rollback()
            raise

        # 12. Return created task
        return new_task

    @staticmethod
    def get_all_tasks(db:Session,current_user:User):
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code = status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to view all tasks"
            )
        return TaskRepository.get_all(db)

    @staticmethod
    def get_tasks_by_group(db: Session, group_id: str, current_user: User):

        if current_user.role == UserRole.STAFF:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to view group tasks"
            )

        if current_user.role == UserRole.GROUP_OWNER and current_user.group_id != group_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to view other group tasks"
            )

        group_db = GroupRepository.get_by_group_id(db, group_id)

        if group_db is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )

        return TaskRepository.get_tasks_by_group(db, group_id)
        
    @staticmethod
    def get_task_approval_history(db:Session, task_id : str, current_user:User):
        user_db = UserRepository.get_by_employee_id(current_user.employee_id)
        if user_db is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        if current_user.role == UserRole.STAFF:
            raise HTTPException(
                status_code = status.HTTP_403_FORBIDDEN,
                detail= " You are not authorized to check the history"
            )
        task_db = TaskRepository.get_by_task_id(db,task_id)
        if task_db is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        if current_user.role == UserRole.GROUP_OWNER and task_db.group_id != current_user.group_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only access your group task history"
            )
        
    
    @staticmethod
    def get_tasks_by_staff(db: Session,employee_id: str,current_user: User):

        user_db = UserRepository.get_by_employee_id(db, employee_id)

        if user_db is None or user_db.role != UserRole.STAFF:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Staff member not found"
            )

        # STAFF can view only their own tasks
        if current_user.role == UserRole.STAFF:

            if current_user.employee_id != employee_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to view other staff tasks"
                )

        # GROUP_OWNER can view staff belonging to their group
        elif current_user.role == UserRole.GROUP_OWNER:

            if current_user.group_id != user_db.group_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to view other group staff tasks"
                )

        # Only ADMIN, GROUP_OWNER and STAFF are allowed
        elif current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to view staff tasks"
            )

        return TaskRepository.get_tasks_by_employee(
            db,
            employee_id,
            approved_only=(current_user.role == UserRole.STAFF)
        )   
    
    @staticmethod
    def update_task(db: Session,task_id: str,task_data: TaskUpdate,current_user: User):
        # 1. Get task
        task = TaskRepository.get_by_task_id(db, task_id)

        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        # 2. Check authorization
        if current_user.role == UserRole.GROUP_OWNER:
            if current_user.group_id != task.group_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to update tasks outside your group"
                )

        elif current_user.role == UserRole.STAFF:
            if task.assigned_to != current_user.employee_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to update other staff tasks"
                )

            if task.approval_status != ApprovalStatus.APPROVED:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You can only update approved tasks"
                )

        elif current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to update tasks"
            )

        # 3. Get supplied update fields
        update_data = task_data.model_dump(exclude_unset=True)

        for field in ["title", "assigned_to", "task_status"]:
            if field in update_data and update_data[field] is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"{field} cannot be null"
                )

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields provided for update"
            )

        # 4. Role-based field restrictions
        if current_user.role == UserRole.STAFF:
            allowed_fields = {"description", "task_status"}

            if not set(update_data.keys()).issubset(allowed_fields):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Staff can only update description and task status"
                )

        # 5. Validate assigned employee
        if "assigned_to" in update_data:
            assigned_user = UserRepository.get_by_employee_id(
                db, update_data["assigned_to"]
            )

            if (
                assigned_user is None
                or not assigned_user.is_active
                or assigned_user.role != UserRole.STAFF
                or assigned_user.group_id != task.group_id
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid staff assignment for this group"
                )

        # 6. Validate task completion
        new_status = update_data.get("task_status", task.task_status)
        new_description = update_data.get("description", task.description)

        if new_status == TaskStatus.COMPLETED:
            if not new_description or not new_description.strip():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Description is required to complete a task"
                )

        # 7. Apply updates
        for field, value in update_data.items():
            setattr(task, field, value)

        # 8. Save changes
        return TaskRepository.update(db, task)

    @staticmethod
    def update_task_approval(db: Session,task_id: str,task_data: TaskApprovalUpdate,current_user: User):
        # 1. Check admin authorization
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admin can approve or reject tasks"
            )

        # 2. Get existing task
        task = TaskRepository.get_by_task_id(db, task_id)

        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        # 3. Check pending approval
        if task.approval_status != ApprovalStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only pending tasks can be approved or rejected"
            )

        try:
            # 4. Update TASK table
            task.approval_status = ApprovalStatus(
                task_data.approval_status.value
            )

            # 5. Create new approval history record
            approval = TaskApproval(
                task_id=task.task_id,
                approved_by=current_user.employee_id,
                approval_status=ApprovalDecision(
                    task_data.approval_status.value
                )
            )

            # 6. Add record to TASK_APPROVALS table
            TaskApprovalRepository.add(db, approval)

            # 7. Commit both table changes
            db.commit()

            db.refresh(task)
            db.refresh(approval)

            return task

        except SQLAlchemyError:
            db.rollback()
            raise