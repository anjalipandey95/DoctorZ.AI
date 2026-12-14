from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime

from doctorz_common.errors import InvalidInput

MAX_LEN = 100


@dataclass(frozen=True)
class PingResult:
    message: str
    db_ok: bool
    server_time: datetime
    echo: str


async def ping(message: str, check_db: Callable[[], Awaitable[bool]]) -> PingResult:
    if len(message) > MAX_LEN:
        raise InvalidInput(f"Message is too long (max {MAX_LEN} characters).")
    return PingResult("pong", await check_db(), datetime.now(UTC), message)