# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

All commands run from `D:\DrivingSchool2\backend` unless noted.

**Run development server:**
```bash
uvicorn app.main:main_app --host localhost --port 8000 --reload
```

**Apply database migrations** (run from `app/` directory):
```bash
cd app
alembic upgrade head
```

**Generate a new migration** (run from `app/` directory):
```bash
cd app
alembic revision --autogenerate -m "describe_change"
```

**Format code:**
```bash
black app/
```

**Generate RSA keys for JWT** (one-time setup, run from `app/certs/`):
```bash
cd app/certs
openssl genrsa -out jwt-private.pem 2048
openssl rsa -in jwt-private.pem -outform PEM -pubout -out jwt-public.pem
```

## Architecture

The project follows a **Controller → Service → Repository + Unit of Work** pattern over an async SQLAlchemy + PostgreSQL stack.

```
app/controllers/     ← FastAPI APIRouter handlers (HTTP layer)
app/services/        ← Business logic (currently empty, being built)
app/repositories/    ← Data access (currently empty, being built)
app/core/unit_of_work/  ← Transaction management (implemented)
app/core/models/     ← SQLAlchemy ORM models
app/core/schemas/    ← Pydantic DTOs (currently empty, being built)
app/auth/            ← JWT authentication (implemented)
```

### Unit of Work

`SQLAlchemyUnitOfWork` (`app/core/unit_of_work/sqlalchemy_uow.py`) is the transaction boundary. Use it as an async context manager injected via FastAPI `Depends`. On successful exit it commits; on exception it rolls back. When adding repositories, attach them as attributes in `__init__` (see commented-out examples in the file).

### Database & Configuration

`DatabaseHelper` (`app/core/models/db_helper.py`) manages the async engine and session factory. Sessions are obtained via `db_helper.session_getter()` as a FastAPI dependency.

Settings are loaded via Pydantic BaseSettings from `app/.env` using the prefix `APP_CONFIG__` with `__` as the nested delimiter:
- `APP_CONFIG__DB__URL` — asyncpg DSN
- `APP_CONFIG__DB__ECHO` — SQL echo logging

Key config values live in `app/core/config.py`: `RunConfig`, `DatabaseConfig`, `AuthJWT`, `UserRoles`, `WorkingInfo`.

### Authentication

RS256 JWT with asymmetric key pair (`app/certs/jwt-private.pem` / `jwt-public.pem`). `app/auth/utils.py` handles encode/decode and bcrypt password hashing. `app/auth/user.py` provides FastAPI dependencies for token validation and user lookup. Access tokens expire in 7 days (configured in `AuthJWT`).

### Domain Model

Core entities and their relationships:

- **User** — students, instructors, and admins; linked to a **Role**
- **Category** + **Transmission** — driving category (A, B, C…) and gearbox type; joined by **CategoryTransmission** which holds lesson counts, durations, and eligibility rules
- **Group** — a study cohort with one instructor, one category, and a `GroupStudyStatus` (CREATED → STUDYING → FINISHED)
- **StudyRequest** — a student's application for a category/transmission (PENDING / ACCEPTED / REJECTED)
- **StudyPlan** — enrolment after request acceptance; tracks theory/practice completion
- **GroupSchedule** — theory lesson slots (date, time, cabinet, instructor)
- **PracticeSchedule** — individual driving lesson slots (date, time, student, instructor, vehicle)
- **PracticeGroupStudy** — junction of group + transmission specifying practice lesson parameters
- **InstructorCategoryTransmission** — instructor qualification records (composite PK)
- **Vehicle** — training cars linked to a CategoryTransmission
- **Cabinet** — physical classrooms for theory lessons
- **Testing** — multilingual (uk/en) theory test questions with JSONB options
- **EmailVerification** — token-based email confirmation flow

All models use SQLAlchemy 2.0 `Mapped` / `mapped_column` style with bidirectional relationships and `TYPE_CHECKING` guards to avoid circular imports. The `Base` class (`app/core/models/base.py`) applies a naming convention for constraints (pk_, fk_, uq_, ck_, ix_).

### Alembic

Migrations live in `app/alembic/versions/` with timestamp-prefixed filenames. `env.py` is configured for async execution (`async_engine_from_config`). Alembic runs Black automatically on generated migration files (configured in `app/alembic.ini`).

### CORS

The FastAPI app (`app/main.py`) allows origins `http://localhost:8000` and `http://localhost:5173` (Vite frontend dev server) with full credentials support.
