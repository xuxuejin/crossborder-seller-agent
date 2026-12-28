import json
import logging
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

SENSITIVE_KEYS = {
    "password",
    "token",
    "authorization",
    "api_key",
    "secret",
    "cookie",
}


class RequestContextFilter(logging.Filter):
    """给每条日志记录补上当前请求的 request ID"""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_var.get()  # 动态往 record 上挂载 request_id
        return True


def sanitize_data(value: Any) -> Any:
    """递归隐藏结构化日志数据中的敏感字段。"""
    if isinstance(value, dict):
        return {
            str(k): ("***" if str(k).lower() in SENSITIVE_KEYS else sanitize_data(v))
            for k, v in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [sanitize_data(item) for item in value]
    return value


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            # "ts": datetime.now(UTC).isoformat(),
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "request_id": getattr(record, "request_id", "-"),
            "logger": record.name,
            "msg": record.getMessage(),
        }

        extra_data = getattr(record, "extra_data", None)
        if extra_data is not None:
            payload["data"] = sanitize_data(extra_data)

        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=False, default=str)


def setup_logging(level: str = "INFO", json_logs: bool = True) -> None:
    """配置进程级日志输出。"""

    normalized_level = level.upper()
    level_mapping = logging.getLevelNamesMapping()

    if normalized_level not in level_mapping:
        raise ValueError(f"Invalid log level: {level}")

    numeric_level = level_mapping[normalized_level]

    handler = logging.StreamHandler()
    handler.setLevel(numeric_level)
    handler.addFilter(RequestContextFilter())

    if json_logs:
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)s | [%(request_id)s] | %(name)s | %(message)s"
            )
        )

    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(numeric_level)
    root.addHandler(handler)

    # 让 uvicorn 的日志也走同一套格式，减少双份噪音
    for name in ("uvicorn", "uvicorn.error"):
        uv_logger = logging.getLogger(name)
        uv_logger.handlers = [handler]
        uv_logger.propagate = False

    # 如果你不想看 uvicorn 默认那行无 request_id 的 access log，可降级或关掉
    uv_access = logging.getLogger("uvicorn.access")
    uv_access.handlers = []
    uv_access.propagate = False
