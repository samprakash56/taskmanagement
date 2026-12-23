
from pydantic import BaseModel, Field, ConfigDict
from taskmanagement.models.task import ApprovalStatus, TaskStatus
from taskmanagement.models.task_approval import ApprovalDecision


# 1. Used when Admin or Group Owner creates a task
class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str | None = Field(
        default=None,
        min_length=5,
        max_length=500
    )
    group_id: str = Field(min_length=3, max_length=20)
    assigned_to: str = Field(min_length=3, max_length=20)


# 2. Used when returning task details
class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    task_id: str
    title: str
    description: str 
    created_by: str
    group_id: str
    assigned_to: str
    approval_status: ApprovalStatus
    task_status: TaskStatus


# 3. Used when updating task details
class TaskUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=150
    )

    description: str | None = Field(
        default=None,
        min_length=5,
        max_length=500
    )

    assigned_to: str | None = None
    task_status: TaskStatus | None = None
    model_config = ConfigDict(extra="forbid")

# 4. Used when Staff updates task progress
class TaskStatusUpdate(BaseModel):
    task_status: TaskStatus


# 5. Used when Admin approves or rejects a task
class TaskApprovalUpdate(BaseModel):
    approval_status: ApprovalDecision
