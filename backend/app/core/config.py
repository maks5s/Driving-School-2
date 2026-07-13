from datetime import time
from pathlib import Path
import re
from pydantic import BaseModel, PostgresDsn, EmailStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).parent.parent


class RunConfig(BaseModel):
    host: str = "localhost"
    port: int = 8000
    insert_sample_data: bool = False
    frontend_url: str = "http://localhost:5173"


class ApiPrefix(BaseModel):
    prefix: str = "/api"


class DatabaseConfig(BaseModel):
    # DB connections
    url: PostgresDsn

    # SQLA parameters
    echo: bool = False
    echo_pool: bool = False
    pool_size: int = 5
    max_overflow: int = 10

    naming_convention: dict[str, str] = {
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }


class AuthJWT(BaseModel):
    private_key_path: Path = BASE_DIR / "certs" / "jwt-private.pem"
    public_key_path: Path = BASE_DIR / "certs" / "jwt-public.pem"
    algorithm: str = "RS256"
    access_token_expire_minutes: int = 60 * 24 * 7
    token_type: str = "Bearer"
    verification_token_expire_hours: int = 24


class UserRoles(BaseModel):
    admin: str = "admin"
    student: str = "student"
    instructor: str = "instructor"


class WorkingInfo(BaseModel):
    working_start_time: time = time(hour=8, minute=0)
    working_end_time: time = time(hour=20, minute=0)
    admin_email_example: EmailStr = 'admin@example.com'
    minimum_student_age: int = 16
    minimum_instructor_age: int = 18


class Tests(BaseModel):
    tests_amount: int = 20
    archive_tests_filename: str = "tests.json"


class SmtpConfig(BaseModel):
    host: str
    port: int
    user: str
    password: str
    sender_email: str
    from_email_name: str = "Driving School"


class MinioConfig(BaseModel):
    endpoint: str = "localhost:9000"
    access_key: str = ""
    secret_key: str = ""
    bucket: str = "testing-images"
    secure: bool = False
    public_url: str = "http://localhost:9000"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="APP_CONFIG__"
    )
    run: RunConfig = RunConfig()
    api: ApiPrefix = ApiPrefix()
    db: DatabaseConfig
    auth_jwt: AuthJWT = AuthJWT()
    roles: UserRoles = UserRoles()
    working_info: WorkingInfo = WorkingInfo()
    tests: Tests = Tests()
    smtp: SmtpConfig
    minio: MinioConfig = MinioConfig()


settings = Settings()
