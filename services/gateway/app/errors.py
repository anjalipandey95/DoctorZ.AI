import grpc
from graphql import GraphQLError

from doctorz_common.context import request_ctx
from doctorz_common.errors import GRPC_TO_GRAPHQL

FRIENDLY = {
    "SERVICE_UNAVAILABLE": "A backend service is not available. Please try again.",
    "TIMEOUT": "The server took too long. Please try again.",
    "INTERNAL": "Something went wrong. Please try again.",
}
SHOW_DETAILS = {"BAD_USER_INPUT", "NOT_FOUND", "CONFLICT", "FORBIDDEN", "RATE_LIMITED"}


def to_graphql_error(e: grpc.aio.AioRpcError) -> GraphQLError:
    code = GRPC_TO_GRAPHQL.get(e.code(), "INTERNAL")
    msg = (e.details() or code) if code in SHOW_DETAILS else FRIENDLY.get(code, FRIENDLY["INTERNAL"])
    ctx = request_ctx.get()
    return GraphQLError(msg, extensions={"code": code, "requestId": ctx.request_id if ctx else None})