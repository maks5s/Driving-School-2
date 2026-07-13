"""Unit tests for UserService."""
import pytest
from datetime import date, timedelta
from fastapi import HTTPException, BackgroundTasks

from services.user_service import UserService
from core.schemas.user import UserSchema, UserCreateSchema, UserUpdateSchema
from core.schemas.role import RoleSchema
from auth.utils import hash_password
from fakes.uow import FakeUnitOfWork


def make_user(
    id: int,
    email: str,
    role_id: int,
    birthday: date,
    is_active: bool = True,
    is_email_verified: bool = True,
) -> UserSchema:
    return UserSchema(
        id=id, email=email, first_name="Test", last_name="User",
        patronymic=None, birthday=birthday,
        hashed_password=hash_password("password123"),
        is_active=is_active, is_email_verified=is_email_verified,
        role_id=role_id,
    )

_date = date.today()
# ADULT_BIRTHDAY = date.today() - timedelta(days=20 * 365)
ADULT_BIRTHDAY = date(day=_date.day, month=_date.month, year=_date.year - 20)
# 17*365 days ago is ~4 days after the "17-year anniversary" due to leap years,
# so _calculate_age returns 16 (>= minimum_student_age=16).
# STUDENT_MIN_BIRTHDAY = date.today() - timedelta(days=17 * 365)
STUDENT_MIN_BIRTHDAY = date(day=_date.day, month=_date.month, year=_date.year - 16)
# 16*365 days ago equals the schema le-boundary and _calculate_age returns 15 (too young).
# TOO_YOUNG_BIRTHDAY = date.today() - timedelta(days=16 * 365)
# INSTRUCTOR_MIN_BIRTHDAY = date.today() - timedelta(days=18 * 365)
TOO_YOUNG_BIRTHDAY = date(day=_date.day, month=_date.month, year=_date.year - 16) + timedelta(days=1)
INSTRUCTOR_MIN_BIRTHDAY = date(day=_date.day, month=_date.month, year=_date.year - 18)


async def test_get_user_by_email_found():
    uow = FakeUnitOfWork()
    uow.users._users = [make_user(1, "test@example.com", role_id=2, birthday=ADULT_BIRTHDAY)]
    service = UserService(uow=uow)
    result = await service.get_user_by_email("test@example.com")
    assert result.email == "test@example.com"


async def test_get_user_by_email_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = UserService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.get_user_by_email("nobody@example.com")
    assert exc_info.value.status_code == 404


async def test_create_user_success_student():
    uow = FakeUnitOfWork()
    service = UserService(uow=uow)
    bg = BackgroundTasks()
    data = UserCreateSchema(
        email="new_student@example.com",
        first_name="Ivan", last_name="Petrenko",
        birthday=STUDENT_MIN_BIRTHDAY,
        password="password123",
    )
    result = await service.create_user(data, "student", bg)
    assert result.email == "new_student@example.com"
    assert result.is_active is True
    assert result.is_email_verified is False


async def test_create_student_too_young_raises_400():
    uow = FakeUnitOfWork()
    service = UserService(uow=uow)
    bg = BackgroundTasks()
    data = UserCreateSchema(
        email="young@example.com", first_name="Young", last_name="One",
        birthday=TOO_YOUNG_BIRTHDAY, password="password123",
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.create_user(data, "student", bg)
    assert exc_info.value.status_code == 400


async def test_create_instructor_too_young_raises_400():
    uow = FakeUnitOfWork()
    service = UserService(uow=uow)
    bg = BackgroundTasks()
    # 17 years old — below minimum instructor age (18)
    young_birthday = date.today() - timedelta(days=17 * 365)
    data = UserCreateSchema(
        email="young_inst@example.com", first_name="Young", last_name="Instructor",
        birthday=young_birthday, password="password123",
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.create_user(data, "instructor", bg)
    assert exc_info.value.status_code == 400


async def test_create_user_email_already_registered_raises_409():
    uow = FakeUnitOfWork()
    uow.users._users = [make_user(1, "existing@example.com", role_id=2, birthday=ADULT_BIRTHDAY)]
    service = UserService(uow=uow)
    bg = BackgroundTasks()
    data = UserCreateSchema(
        email="existing@example.com", first_name="Another", last_name="User",
        birthday=ADULT_BIRTHDAY, password="password123",
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.create_user(data, "student", bg)
    assert exc_info.value.status_code == 409


async def test_update_user_success():
    uow = FakeUnitOfWork()
    uow.users._users = [make_user(1, "user@example.com", role_id=2, birthday=ADULT_BIRTHDAY)]
    service = UserService(uow=uow)
    data = UserUpdateSchema(
        email="user@example.com", first_name="Updated", last_name="Name",
        birthday=ADULT_BIRTHDAY,
    )
    result = await service.update_user(1, data)
    assert result.first_name == "Updated"


async def test_update_user_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = UserService(uow=uow)
    data = UserUpdateSchema(
        email="nobody@example.com", first_name="X", last_name="Y",
        birthday=ADULT_BIRTHDAY,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_user(999, data)
    assert exc_info.value.status_code == 404


async def test_update_password_success():
    uow = FakeUnitOfWork()
    hashed = hash_password("old_pass")
    uow.users._users = [
        UserSchema(
            id=1, email="u@e.com", first_name="A", last_name="B",
            birthday=ADULT_BIRTHDAY, hashed_password=hashed,
            is_active=True, is_email_verified=True, role_id=2,
        )
    ]
    service = UserService(uow=uow)
    result = await service.update_user_password(1, "old_pass", "new_pass_secure")
    # Password changed — new hash stored
    assert result.hashed_password != hashed


async def test_update_password_user_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = UserService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_user_password(999, "old", "new")
    assert exc_info.value.status_code == 404


async def test_update_password_wrong_old_password_raises_403():
    uow = FakeUnitOfWork()
    uow.users._users = [
        UserSchema(
            id=1, email="u@e.com", first_name="A", last_name="B",
            birthday=ADULT_BIRTHDAY, hashed_password=hash_password("correct_pass"),
            is_active=True, is_email_verified=True, role_id=2,
        )
    ]
    service = UserService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_user_password(1, "wrong_pass", "new_pass")
    assert exc_info.value.status_code == 403
