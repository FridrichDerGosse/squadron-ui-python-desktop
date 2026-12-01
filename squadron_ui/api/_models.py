"""
<Description>.

| ``Path``: squadron_ui/api/_models.py
| ``Project``: squadron-ui-python-desktop
| ``Created``: 26.11.2026
| ``Authors``: LukasKrah
"""

from pydantic import BaseModel, TypeAdapter

type ApiTokenType = str


class UserResponse(BaseModel):
    id: int
    username: str
    status: int
    info: str


UserResponseList: TypeAdapter[list[UserResponse]] = TypeAdapter(list[UserResponse])


class RegisterResponse(BaseModel):
    success: bool
    user: UserResponse


class LoginResponse(BaseModel):
    access_token: ApiTokenType
    token_type: str


class StatusResponse(BaseModel):
    status: int
    info: str


StatusResponseList: TypeAdapter[list[StatusResponse]] = TypeAdapter(
    list[StatusResponse]
)


class AlertResponse(BaseModel):
    id: int
    priority_level: str
    title: str
    info: str
    time: int
    alerted_by: str


AlertResponseList: TypeAdapter[list[AlertResponse]] = TypeAdapter(list[AlertResponse])
