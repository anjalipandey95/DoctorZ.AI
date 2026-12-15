from __future__ import annotations
import hmac
import time
from typing import Any

import grpc

from .context import RequestContext, request_ctx
from .errors import DoctorZError
from .logging import get_logger
from .metrics import GRPC_REQUESTS, GRPC_SECONDS

log = get_logger(__name__)
EXEMPT = "/grpc.health.v1.Health/"


def _deny(code: grpc.StatusCode, msg: str) -> grpc.RpcMethodHandler[Any, Any]:
    async def behavior(request: Any, context: grpc.aio.ServicerContext[Any, Any]) -> None:
        await context.abort(code, msg)

    return grpc.unary_unary_rpc_method_handler(behavior)


class ContextServerInterceptor(grpc.aio.ServerInterceptor):  #type: ignore[misc]
    def __init__(self, service: str, internal_token: str) -> None:
        self._service = service
        self._token = internal_token.encode()

    async def intercept_service(self, continuation: Any, details: Any) -> Any:
        handler = await continuation(details)
        if handler is None or details.method.startswith(EXEMPT):
            return handler
        md = {k: v for k, v in (details.invocation_metadata or ()) if isinstance(v, str)}
        if not hmac.compare_digest(md.get("x-internal-token", "").encode(), self._token):
            return _deny(grpc.StatusCode.UNAUTHENTICATED, "missing or bad internal token")
        if handler.unary_unary is None:
            return handler
        ctx = RequestContext.from_metadata(md)
        inner = handler.unary_unary
        method = details.method

        async def behavior(request: Any, context: grpc.aio.ServicerContext[Any, Any]) -> Any:
            token = request_ctx.set(ctx)
            start = time.perf_counter()
            code = "OK"
            try:
                return await inner(request, context)
            except grpc.aio.AbortError:
                code = "ABORTED_BY_HANDLER"
                raise
            except DoctorZError as e:
                code = e.grpc_status.name
                await context.abort(e.grpc_status, e.public_message)
            except Exception:
                code = "INTERNAL"
                log.exception("unhandled_error", method=method)
                await context.abort(
                    grpc.StatusCode.INTERNAL,
                    f"internal error (request_id={ctx.request_id})",
                )
            finally:
                GRPC_REQUESTS.labels(self._service, method, code).inc()
                GRPC_SECONDS.labels(self._service, method).observe(time.perf_counter() - start)
                request_ctx.reset(token)

        return grpc.unary_unary_rpc_method_handler(
            behavior,
            request_deserializer=handler.request_deserializer,
            response_serializer=handler.response_serializer,
        )