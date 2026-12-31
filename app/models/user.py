from sqlalchemy import Boolean, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):
    """用户表"""

    __tablename__ = "users"

    username: Mapped[str] = mapped_column(
        String(64), unique=True, nullable=False, index=True, comment="用户姓名"
    )
    nickname: Mapped[str] = mapped_column(
        String(64), nullable=False, default="", comment="用户昵称"
    )
    avatar: Mapped[str] = mapped_column(
        String(255), nullable=False, default="", comment="用户头像URL"
    )

    # 联系方式
    phone_number: Mapped[str | None] = mapped_column(
        String(32), unique=True, index=True, nullable=False, comment="手机号"
    )
    email: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False, comment="用户邮箱"
    )

    # 认证和权限相关字段
    password: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="密码哈希值"
    )
    is_admin: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, comment="是否为管理员"
    )

    # 业务字段
    gender: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=0, comment="性别:1=男, 2=女, 0=未知"
    )
    login_ip: Mapped[str | None] = mapped_column(
        String(64), nullable=True, comment="上次登录IP"
    )

    def __repr__(self) -> str:
        return f"<User {self.username}>"
