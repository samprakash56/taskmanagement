from pydantic import BaseModel, EmailStr, Field, ConfigDict
from taskmanagement.models.user import UserRole

class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    role: UserRole
    group_id: str | None = None

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    employee_id : str
    full_name : str
    email: EmailStr
    role: UserRole
    is_active : bool
    must_change_password : bool

class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    email: EmailStr | None = None

class UserPassUpdate(BaseModel):
    password: str = Field(min_length=8, max_length=128)

class UserRoleUpdate(BaseModel):
    role : UserRole

class UserCreatedResponse(UserResponse):
    temporary_password: str

class UserListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    employee_id: str
    full_name: str
    role: UserRole
    is_active: bool
    email: EmailStr

class UserDeleteResponse(BaseModel):
    status : str