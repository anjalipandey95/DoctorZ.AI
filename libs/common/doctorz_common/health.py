import grpc
from grpc_health.v1 import health, health_pb2, health_pb2_grpc


async def add_health(server: grpc.aio.Server) -> health.aio.HealthServicer:
    servicer = health.aio.HealthServicer()
    health_pb2_grpc.add_HealthServicer_to_server(servicer, server)
    await servicer.set("", health_pb2.HealthCheckResponse.NOT_SERVING)
    return servicer


async def mark_serving(servicer: health.aio.HealthServicer, *names: str) -> None:
    for name in ("", *names):
        await servicer.set(name, health_pb2.HealthCheckResponse.SERVING)