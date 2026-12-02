import grpc


class DoctorZError(Exception):
    grpc_status = grpc.StatusCode.INTERNAL

    def __init__(self, public_message: str = "Something went wrong") -> None:
        super().__init__(public_message)
        self.public_message = public_message


class InvalidInput(DoctorZError):    grpc_status = grpc.StatusCode.INVALID_ARGUMENT
class Unauthenticated(DoctorZError): grpc_status = grpc.StatusCode.UNAUTHENTICATED
class Forbidden(DoctorZError):       grpc_status = grpc.StatusCode.PERMISSION_DENIED
class NotFound(DoctorZError):        grpc_status = grpc.StatusCode.NOT_FOUND
class Conflict(DoctorZError):        grpc_status = grpc.StatusCode.ALREADY_EXISTS
class RateLimited(DoctorZError):     grpc_status = grpc.StatusCode.RESOURCE_EXHAUSTED
class Unavailable(DoctorZError):     grpc_status = grpc.StatusCode.UNAVAILABLE


GRPC_TO_GRAPHQL: dict[grpc.StatusCode, str] = {
    grpc.StatusCode.INVALID_ARGUMENT: "BAD_USER_INPUT",
    grpc.StatusCode.UNAUTHENTICATED: "UNAUTHENTICATED",
    grpc.StatusCode.PERMISSION_DENIED: "FORBIDDEN",
    grpc.StatusCode.NOT_FOUND: "NOT_FOUND",
    grpc.StatusCode.ALREADY_EXISTS: "CONFLICT",
    grpc.StatusCode.RESOURCE_EXHAUSTED: "RATE_LIMITED",
    grpc.StatusCode.UNAVAILABLE: "SERVICE_UNAVAILABLE",
    grpc.StatusCode.DEADLINE_EXCEEDED: "TIMEOUT",
    grpc.StatusCode.INTERNAL: "INTERNAL",
}