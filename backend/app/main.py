import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from fastapi import FastAPI
from sqlalchemy import text

from controllers import router as api_router
from core.config import settings
from core.models import db_helper

_SAMPLE_DATA_SQL = Path(__file__).parent.parent / "sample_data.sql"

logger = logging.getLogger(__name__)


async def _insert_sample_data() -> None:
    sql = _SAMPLE_DATA_SQL.read_text(encoding="utf-8")
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    async with db_helper.engine.begin() as conn:
        for stmt in statements:
            await conn.execute(text(stmt))


def _init_minio() -> None:
    from core.minio_helper import minio_client

    bucket = settings.minio.bucket
    try:
        if not minio_client.bucket_exists(bucket):
            minio_client.make_bucket(bucket)
        policy = json.dumps({
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Principal": {"AWS": ["*"]},
                    "Action": ["s3:GetObject"],
                    "Resource": [f"arn:aws:s3:::{bucket}/*"],
                }
            ],
        })
        minio_client.set_bucket_policy(bucket, policy)
    except Exception as e:
        logger.warning("MinIO initialization failed: %s. Image upload will not work.", e)


@asynccontextmanager
async def lifespan(app: FastAPI):
    _init_minio()
    if settings.run.insert_sample_data:
        await _insert_sample_data()
    yield
    await db_helper.dispose()


main_app = FastAPI(
    lifespan=lifespan,
)
main_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

main_app.include_router(api_router)

if __name__ == "__main__":
    uvicorn.run("main:main_app", host=settings.run.host, port=settings.run.port, reload=True)
