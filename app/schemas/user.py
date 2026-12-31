from pydantic import BaseModel, ConfigDict, EmailStr

from app.utils.to_ts_ms import TimestampMs


class UserBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    username: str
    email: EmailStr


class UserOut(UserBase):
    """通用用户信息"""

    id: int
    create_time: TimestampMs = None


class UserDetailOut(UserOut):
    """完整用户信息"""

    is_active: bool = True
    update_time: TimestampMs = None
