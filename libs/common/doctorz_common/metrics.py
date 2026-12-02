from prometheus_client import Counter, Histogram, start_http_server

GRPC_REQUESTS = Counter(
    "grpc_server_requests_total",
    "gRPC requests",
    ["service", "method", "code"],
)
GRPC_SECONDS = Histogram(
    "grpc_server_handling_seconds",
    "gRPC handling time",
    ["service", "method"],
)


def start_metrics_server(port: int) -> None:
    start_http_server(port)