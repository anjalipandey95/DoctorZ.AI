from typing import Any

import grpc

from .context import request_ctx


class ContextClientInterceptor(grpc.aio.UnaryUnaryClientInterceptor):  #type: ignore[misc]
    """Copies request context + internal token to every outgoing call. Adds a default deadline."""

    def __init__(self, internal_token: str, default_timeout: float = 3.0) -> None:
        self._token = internal_token
        self._timeout = default_timeout

    async def intercept_unary_unary(
        self, continuation: Any, details: Any, request: Any
    ) -> Any:
        md = grpc.aio.Metadata(*(details.metadata or ()))
        ctx = request_ctx.get()
        if ctx is not None:
            for k, v in ctx.to_metadata():
                md.add(k, v)
        md.add("x-internal-token", self._token)
        new = details._replace(metadata=md, timeout=details.timeout or self._timeout)
        return await continuation(new, request)


def make_channel(addr: str, internal_token: str) -> grpc.aio.Channel:
    return grpc.aio.insecure_channel(
        addr, interceptors=[ContextClientInterceptor(internal_token)]
    )