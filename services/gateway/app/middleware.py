import re
from collections.abc import Awaitable, Callable
from uuid import uuid4

from fastapi import Request, Response
from fastapi.responses import JSONResponse

from doctorz_common.context import RequestContext, request_ctx

RID_OK = re.compile(r"^[A-Za-z0-9-]{8,64}$")
MAX_BODY = 20_000


async def request_context_mw(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    if int(request.headers.get("content-length") or 0) > MAX_BODY:
        return JSONResponse({"error": "Request is too large"}, status_code=413)
    rid = request.headers.get("x-request-id", "")
    rid = rid if RID_OK.match(rid) else uuid4().hex
    token = request_ctx.set(
        RequestContext(
            request_id=rid,
            ip=request.client.host if request.client else None,
        )
    )
    try:
        response = await call_next(request)
    finally:
        request_ctx.reset(token)
    response.headers["X-Request-ID"] = rid
    return response