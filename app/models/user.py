from sqlalchemy import Boolean, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):
    """
    用户表
    """

    __tablename__ = "users"

    username: Mapped[str] = mapped_column(
        String(64), unique=True, nullable=False, index=True, comment="用户姓名"
    )
    nickname: Mapped[str] = mapped_column(String(64), comment="用户昵称")
    avatar: Mapped[str] = mapped_column(String(255), comment="用户头像URL")

    # 联系方式
    phone_number: Mapped[str] = mapped_column(
        String(32), unique=True, index=True, comment="手机号"
    )
    email: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, comment="用户邮箱"
    )
    # 认证和权限相关字段
    password: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="密码哈希值"
    )
    is_admin: Mapped[str] = mapped_column(
        Boolean, default=False, comment="是否为管理员"
    )

    # 业务字段
    gender: Mapped[str] = mapped_column(SmallInteger, comment="性别:1=男, 2=女, 0=未知")
    login_ip: Mapped[str] = mapped_column(String(64), comment="上次登录IP")

    def __repr__(self):
        return f"<User {self.username}>"
