
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from taskmanagement.models.task import ApprovalStatus, Task


class TaskRepository:

    # Get all tasks
    @staticmethod
    def get_all(db: Session):
        return db.query(Task).all()

    # Get a task using its business ID
    @staticmethod
    def get_by_task_id(db: Session, task_id: str):
        return db.query(Task).filter(
            Task.task_id == task_id
        ).first()

    # Get all tasks belonging to a group
    @staticmethod
    def get_tasks_by_group(db: Session, group_id: str):
        return db.query(Task).filter(
            Task.group_id == group_id
        ).all()

    # Get all tasks assigned to an employee
    @staticmethod
    def get_tasks_by_employee(
        db: Session,
        employee_id: str,
        approved_only: bool = False
    ):
        query = db.query(Task).filter(
            Task.assigned_to == employee_id
        )

        if approved_only:
            query = query.filter(
                Task.approval_status == ApprovalStatus.APPROVED
            )

        return query.all()


    # Create a task
    @staticmethod
    def create(db: Session, task: Task):
        try:
            db.add(task)
            db.commit()
            db.refresh(task)
        except SQLAlchemyError:
            db.rollback()
            raise

        return task

    @staticmethod
    def add(db: Session, task: Task):
        db.add(task)
        return task

    # Update task details
    @staticmethod
    def update(db: Session, task: Task):
        try:
            db.commit()
            db.refresh(task)
        except SQLAlchemyError:
            db.rollback()
            raise

        return task

    # Delete a task
    @staticmethod
    def delete(db: Session, task: Task):
        try:
            db.delete(task)
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            raise

        return True
