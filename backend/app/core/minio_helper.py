from minio import Minio

from core.config import settings


def create_minio_client() -> Minio:
    return Minio(
        endpoint=settings.minio.endpoint,
        access_key=settings.minio.access_key,
        secret_key=settings.minio.secret_key,
        secure=settings.minio.secure,
    )


minio_client = create_minio_client()
