import pytest

from app.logic.ping import ping
from doctorz_common.errors import InvalidInput


async def _db_up() -> bool:
    return True


async def _db_down() -> bool:
    return False


async def test_ping_ok() -> None:
    res = await ping("hi", _db_up)
    assert res.message == "pong"
    assert res.db_ok is True
    assert res.echo == "hi"


async def test_ping_db_down() -> None:
    res = await ping("hi", _db_down)
    assert res.message == "pong"
    assert res.db_ok is False


async def test_ping_too_long() -> None:
    with pytest.raises(InvalidInput):
        await ping("x" * 101, _db_up)