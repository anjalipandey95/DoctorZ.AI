from doctorz_common.config import BaseServiceSettings


class GatewaySettings(BaseServiceSettings):
    service_name: str = "gateway"
    metrics_port: int = 9100
    identity_service_addr: str = "localhost:50051"
    cors_origins: str = "http://localhost:5173,http://localhost:5174,http://localhost:5175"
    version: str = "0.1.0"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]