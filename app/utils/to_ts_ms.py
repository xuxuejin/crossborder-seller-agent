from datetime import UTC, datetime
from typing import Annotated

from pydantic import BeforeValidator


def _to_ts_ms(value: object) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool):
        raise TypeError("bool is not a valid timestamp")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value * 1000) if value < 1e11 else int(value)
    if isinstance(value, datetime):
        aware = (
            value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)
        )
        return int(aware.timestamp() * 1000)
    if isinstance(value, str):
        dt = datetime.fromisoformat(value)
        aware = dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt.astimezone(UTC)
        return int(aware.timestamp() * 1000)
    raise TypeError(f"Unsupported timestamp value: {type(value).__name__}")


TimestampMs = Annotated[int | None, BeforeValidator(_to_ts_ms)]
