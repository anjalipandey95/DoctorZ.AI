import grpc
import pytest
from pydantic import ValidationError

from doctorz_common.config import BaseServiceSettings
from doctorz_common.context import RequestContext
from doctorz_common.errors import GRPC_TO_GRAPHQL, NotFound
from doctorz_common.logging import drop_phi


def test_drop_phi_redacts_top_level() -> None:
    res = drop_phi(None, "info", {"event": "x", "phone": "9876543210"})
    assert res["phone"] == "[REDACTED]"
    assert res["event"] == "x"


def test_drop_phi_redacts_nested() -> None:
    res = drop_phi(None, "info", {"data": {"password": "secret"}})
    assert res["data"]["password"] == "[REDACTED]"


def test_context_metadata_roundtrip() -> None:
    ctx = RequestContext("r1", "u1", "o1", ("doctor",))
    md = dict(ctx.to_metadata())
    assert RequestContext.from_metadata(md) == ctx


def test_context_missing_request_id() -> None:
    ctx = RequestContext.from_metadata({})
    assert len(ctx.request_id) == 32


def test_error_grpc_status() -> None:
    assert NotFound("x").grpc_status == grpc.StatusCode.NOT_FOUND


def test_grpc_to_graphql_map() -> None:
    assert GRPC_TO_GRAPHQL[grpc.StatusCode.UNAVAILABLE] == "SERVICE_UNAVAILABLE"


def test_settings_requires_internal_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("INTERNAL_TOKEN", raising=False)
    with pytest.raises(ValidationError):
        BaseServiceSettings(_env_file=None, service_name="test", metrics_port=9100)  # type: ignore[call-arg]