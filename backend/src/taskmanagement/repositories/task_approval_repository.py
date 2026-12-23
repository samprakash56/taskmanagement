
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from taskmanagement.models.task_approval import TaskApproval


class TaskApprovalRepository:

    # Get all approval records for a task
    @staticmethod
    def get_by_task_id(db: Session, task_id: str):
        return db.query(TaskApproval).filter(
            TaskApproval.task_id == task_id
        ).all()

    # Get all tasks approved/rejected by an admin
    @staticmethod
    def get_by_approver(db: Session, employee_id: str):
        return db.query(TaskApproval).filter(
            TaskApproval.approved_by == employee_id
        ).all()

    # Create an approval record
    @staticmethod
    def create(db: Session, approval: TaskApproval):
        try:
            db.add(approval)
            db.commit()
            db.refresh(approval)
        except SQLAlchemyError:
            db.rollback()
            raise

        return approval

    @staticmethod
    def add(db: Session, approval: TaskApproval):
        db.add(approval)
        return approval