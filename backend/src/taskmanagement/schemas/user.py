from pydantic import BaseModel, EmailStr, Field, ConfigDict
from taskmanagement.models.user import UserRole

from pydantic import field_validator

class UserUpdate(BaseModel):

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    email: EmailStr | None = None
    group_id: str | None = None

    @field_validator("full_name", "email")
    @classmethod
    def validate_required_fields(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value

class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    role: UserRole
    group_id: str | None = None

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    employee_id : str
    full_name : str
    group_id : str | None =None
    email: EmailStr 
    role: UserRole
    is_active : bool
    must_change_password : bool
    

class UserPassUpdate(BaseModel):
    password: str = Field(min_length=8, max_length=128)


class UserRoleUpdate(BaseModel):
    role: UserRole
    group_id: str | None = None

class UserCreatedResponse(UserResponse):
    temporary_password: str

class UserListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    employee_id: str
    full_name: str
    role: UserRole
    is_active: bool
    email: EmailStr 
    group_id: str | None = None

class UserDeleteResponse(BaseModel):
    status : str