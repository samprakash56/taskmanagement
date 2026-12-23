from pydantic import BaseModel, ConfigDict
from taskmanagement.models.task_approval import ApprovalDecision

class TaskApprovalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: str
    approved_by: str
    approval_status: ApprovalDecision

