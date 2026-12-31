from enum import IntEnum, unique


@unique
class BizCode(IntEnum):
    # 成功
    SUCCESS = 0

    # =========================
    # 用户模块 1xxxx
    # =========================
    USER_NOT_FOUND = 10001
    USER_DISABLED = 10002
    USER_ALREADY_EXISTS = 10003
    USERNAME_OR_PASSWORD_ERROR = 10004
    USER_PASSWORD_ERROR = 10005
    USERNAME_ALREADY_EXISTS = 10006
    EMAIL_ALREADY_EXISTS = 10007

    # =========================
    # 商品模块 2xxxx
    # =========================
    SOURCE_ITEM_NOT_FOUND = 20001
    SOURCE_ITEM_ALREADY_EXISTS = 20002
    SOURCE_ITEM_INVALID = 20003
    SOURCE_ITEM_STATUS_ERROR = 20004

    # =========================
    # 认证与权限模块 3xxxx
    # =========================
    TOKEN_INVALID = 30001
    TOKEN_EXPIRED = 30002
    TOKEN_MISSING = 30003
    REFRESH_TOKEN_INVALID = 30004
    PERMISSION_DENIED = 30005

    # =========================
    # 通用请求错误 4xxxx
    # =========================
    INVALID_PARAMS = 40001
    CAPTCHA_ERROR = 40002
    REQUEST_TOO_FREQUENT = 40003
    RESOURCE_CONFLICT = 40004
    RESOURCE_NOT_FOUND = 40005

    # =========================
    # 系统内部错误 5xxxx
    # =========================
    INTERNAL_ERROR = 50001
    DB_ERROR = 50002

    # =========================
    # 第三方服务 6xxxx
    # =========================
    THIRD_PARTY_ERROR = 60001
    THIRD_PARTY_TIMEOUT = 60002
