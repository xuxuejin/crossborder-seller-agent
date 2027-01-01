from pydantic import EmailStr

from app.schemas.base import BaseSchema
from app.utils.to_ts_ms import TimestampMs


class UserBase(BaseSchema):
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
