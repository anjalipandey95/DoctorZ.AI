from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from grpc_health.v1 import health_pb2, health_pb2_grpc
from strawberry.fastapi import GraphQLRouter

from app.config import GatewaySettings
from app.graphql.schema import build_schema
from app.middleware import request_context_mw
from doctorz.identity.v1 import identity_pb2_grpc
from doctorz_common.grpc_client import make_channel
from doctorz_common.logging import configure_logging
from doctorz_common.metrics import start_metrics_server
from doctorz_common.redis import make_redis, redis_ok


def create_app(
    settings: GatewaySettings | None = None, identity_stub: Any = None
) -> FastAPI:
    s = settings or GatewaySettings()  # type: ignore[call-arg]
    configure_logging(s.service_name, s.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        channel = make_channel(s.identity_service_addr, s.internal_token.get_secret_value())
        app.state.identity_channel = channel
        app.state.identity = identity_stub or identity_pb2_grpc.IdentityServiceStub(channel)
        app.state.redis = make_redis(s.redis_url)
        if s.app_env != "test":
            start_metrics_server(s.metrics_port)
        yield
        await channel.close()
        await app.state.redis.aclose()

    app = FastAPI(title="DoctorZ.AI Gateway", lifespan=lifespan, docs_url=None, redoc_url=None)
    app.state.settings = s

    async def get_context(request: Request) -> dict[str, Any]:
        return {"settings": s, "identity": request.app.state.identity, "request": request}

    graphql: GraphQLRouter[Any, Any] = GraphQLRouter(
        build_schema(s.app_env),
        context_getter=get_context,
        graphql_ide="graphiql" if s.app_env == "dev" else None,
    )
    app.include_router(graphql, prefix="/graphql")

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/readyz")
    async def readyz(request: Request) -> JSONResponse:
        ok_redis = await redis_ok(request.app.state.redis)
        try:
            stub = health_pb2_grpc.HealthStub(request.app.state.identity_channel)
            r = await stub.Check(health_pb2.HealthCheckRequest(), timeout=1)
            ok_id = r.status == health_pb2.HealthCheckResponse.SERVING
        except Exception:
            ok_id = False
        ok = ok_redis and ok_id
        return JSONResponse({"redis": ok_redis, "identity": ok_id}, status_code=200 if ok else 503)

    app.middleware("http")(request_context_mw)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=s.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["authorization", "content-type", "x-request-id"],
        expose_headers=["x-request-id"],
    )
    return app


app = create_app()