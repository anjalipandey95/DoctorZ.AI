import asyncio
import signal

import grpc

from app.config import IdentitySettings
from app.db import repo
from app.grpc_handlers.identity_handler import IdentityHandler
from doctorz.identity.v1 import identity_pb2_grpc
from doctorz_common.db import make_engine, make_sessionmaker
from doctorz_common.grpc_server import ContextServerInterceptor
from doctorz_common.health import add_health, mark_serving
from doctorz_common.logging import configure_logging, get_logger
from doctorz_common.metrics import start_metrics_server


async def serve() -> None:
    s = IdentitySettings()    #type: ignore[call-arg]
    configure_logging(s.service_name, s.log_level)
    log = get_logger(__name__)
    start_metrics_server(s.metrics_port)
    engine = make_engine(s.database_url, schema="identity", app_name=s.service_name)
    sm = make_sessionmaker(engine)

    server = grpc.aio.server(
        interceptors=[ContextServerInterceptor(s.service_name, s.internal_token.get_secret_value())]
    )
    identity_pb2_grpc.add_IdentityServiceServicer_to_server(IdentityHandler(sm), server)
    health = await add_health(server)
    server.add_insecure_port(f"[::]:{s.grpc_port}")
    await server.start()

    for attempt in range(30):
        if await repo.check_db(sm):
            break
        log.warning("db_not_ready", attempt=attempt)
        await asyncio.sleep(1)
    await mark_serving(health, "doctorz.identity.v1.IdentityService")
    log.info("service_started", port=s.grpc_port)

    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    try:
        for sig in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(sig, stop.set)
    except NotImplementedError:
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, lambda *_args: loop.call_soon_threadsafe(stop.set))
    await stop.wait()
    await server.stop(grace=5)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(serve())