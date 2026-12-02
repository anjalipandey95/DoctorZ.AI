from contextvars import ContextVar
from dataclasses import dataclass
from uuid import uuid4


@dataclass(frozen=True, slots=True)
class RequestContext:
    request_id: str
    user_id: str | None = None
    org_id: str | None = None
    roles: tuple[str, ...] = ()
    ip: str | None = None

    @classmethod
    def from_metadata(cls, md: dict[str, str]) -> "RequestContext":
        return cls(
            request_id=md.get("x-request-id") or uuid4().hex,
            user_id=md.get("x-user-id") or None,
            org_id=md.get("x-org-id") or None,
            roles=tuple(r for r in md.get("x-roles", "").split(",") if r),
        )

    def to_metadata(self) -> list[tuple[str, str]]:
        return [
            ("x-request-id", self.request_id),
            ("x-user-id", self.user_id or ""),
            ("x-org-id", self.org_id or ""),
            ("x-roles", ",".join(self.roles)),
        ]


request_ctx: ContextVar[RequestContext | None] = ContextVar("request_ctx", default=None)