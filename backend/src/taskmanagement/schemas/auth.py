
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    login_id: str = Field(min_length=1, max_length=150)
    password: str = Field(min_length=1)


class UserLoginResponse(BaseModel):
    employee_id: str
    full_name: str
    email: str
    role: str
    must_change_password: bool
    group_id:str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserLoginResponse

class PasswordChangeRequest(BaseModel):
    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=128)

