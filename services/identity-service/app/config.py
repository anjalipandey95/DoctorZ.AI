from doctorz_common.config import GrpcServiceSettings


class IdentitySettings(GrpcServiceSettings):
    service_name: str = "identity-service"
    grpc_port: int = 50051
    metrics_port: int = 9101