from datetime import UTC, datetime

import grpc
import strawberry
from strawberry.types import Info

from app.errors import to_graphql_error
from app.graphql.security import security_extensions
from doctorz.identity.v1 import identity_pb2


@strawberry.type
class Health:
    status: str
    service: str
    version: str


@strawberry.type
class PingResult:
    message: str
    service: str
    db_ok: bool
    server_time: datetime
    request_id: str


@strawberry.type
class Query:
    @strawberry.field(description="Is the gateway alive? Public.")
    def health(self, info: Info) -> Health:
        return Health(status="ok", service="gateway", version=info.context["settings"].version)

    @strawberry.field(description="Dev check: gateway -> identity-service -> Postgres.")
    async def ping(self, info: Info, message: str = "ping") -> PingResult:
        try:
            r = await info.context["identity"].Ping(identity_pb2.PingRequest(message=message))
        except grpc.aio.AioRpcError as e:
            raise to_graphql_error(e) from None
        return PingResult(
            message=r.message,
            service=r.service,
            db_ok=r.db_ok,
            server_time=r.server_time.ToDatetime(tzinfo=UTC),
            request_id=r.request_id,
        )


def build_schema(app_env: str = "dev") -> strawberry.Schema:
    return strawberry.Schema(query=Query, extensions=security_extensions(app_env))


schema = build_schema()