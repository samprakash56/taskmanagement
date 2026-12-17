
from pydantic import Field,BaseModel, ConfigDict

class GroupCreate(BaseModel):
    group_name: str = Field(min_length=6, max_length=150)

class GroupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    group_id: str = Field(min_length=6, max_length=20)
    group_name: str = Field(min_length=6, max_length=150)


class GroupUpdate(BaseModel):
    group_name: str |None = Field(default=None,min_length=6, max_length=150)