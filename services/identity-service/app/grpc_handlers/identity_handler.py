from typing import Any

from google.protobuf.timestamp_pb2 import Timestamp

from app.db import repo
from app.logic import ping as ping_logic
from doctorz.identity.v1 import identity_pb2, identity_pb2_grpc
from doctorz_common.context import request_ctx
from doctorz_common.logging import get_logger

log = get_logger(__name__)


class IdentityHandler(identity_pb2_grpc.IdentityServiceServicer):  #type: ignore[misc]
    def __init__(self, sm: Any) -> None:
        self._sm = sm

    async def Ping(self, request: Any, context: Any) -> identity_pb2.PingResponse:  # noqa: N802
        result = await ping_logic.ping(request.message, lambda: repo.check_db(self._sm))
        ts = Timestamp()
        ts.FromDatetime(result.server_time)
        ctx = request_ctx.get()
        log.info("ping_handled", db_ok=result.db_ok)
        return identity_pb2.PingResponse(
            message=result.message,
            service="identity-service",
            db_ok=result.db_ok,
            server_time=ts,
            request_id=ctx.request_id if ctx else "",
            echo=result.echo,
        )