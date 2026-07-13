"""Unit tests for AuthService."""
import pytest
from datetime import date, datetime, timedelta
from fastapi import HTTPException, BackgroundTasks

from services.auth_service import AuthService
from core.schemas.user import UserSchema, UserLoginSchema
from core.schemas.email_verification import EmailVerificationSchema
from auth.utils import hash_password
from fakes.uow import FakeUnitOfWork


BIRTHDAY = date.today() - timedelta(days=25 * 365)


def make_verified_user(id: int, email: str, role_id: int = 2) -> UserSchema:
    return UserSchema(
        id=id, email=email, first_name="Test", last_name="User",
        birthday=BIRTHDAY, hashed_password=hash_password("password123"),
        is_active=True, is_email_verified=True, role_id=role_id,
    )


def make_unverified_user(id: int, email: str) -> UserSchema:
    return UserSchema(
        id=id, email=email, first_name="Unverified", last_name="User",
        birthday=BIRTHDAY, hashed_password=hash_password("password123"),
        is_active=True, is_email_verified=False, role_id=2,
    )


FRESH_TOKEN = "550e8400-e29b-41d4-a716-446655440001"
EXPIRED_TOKEN = "550e8400-e29b-41d4-a716-446655440002"


def make_fresh_verification(user_id: int, token: str = FRESH_TOKEN) -> EmailVerificationSchema:
    return EmailVerificationSchema(
        id=1, user_id=user_id, token=token,
        issue_at=datetime.now() - timedelta(hours=1),  # 1 hour ago — still valid (24h limit)
    )


def make_expired_verification(user_id: int, token: str = EXPIRED_TOKEN) -> EmailVerificationSchema:
    return EmailVerificationSchema(
        id=1, user_id=user_id, token=token,
        issue_at=datetime.now() - timedelta(hours=25),  # 25 hours ago — expired
    )


async def test_login_success_returns_token():
    uow = FakeUnitOfWork()
    user = make_verified_user(1, "user@example.com", role_id=2)
    uow.users._users = [user]
    service = AuthService(uow=uow)
    bg = BackgroundTasks()
    data = UserLoginSchema(email="user@example.com", password="password123")
    result = await service.login(data, bg)
    assert result.access_token is not None
    assert result.token_type == "Bearer"


async def test_login_wrong_password_raises_401():
    uow = FakeUnitOfWork()
    user = make_verified_user(1, "user@example.com")
    uow.users._users = [user]
    service = AuthService(uow=uow)
    bg = BackgroundTasks()
    data = UserLoginSchema(email="user@example.com", password="wrong_password")
    with pytest.raises(HTTPException) as exc_info:
        await service.login(data, bg)
    assert exc_info.value.status_code == 401


async def test_login_user_not_found_raises_401():
    uow = FakeUnitOfWork()
    service = AuthService(uow=uow)
    bg = BackgroundTasks()
    data = UserLoginSchema(email="ghost@example.com", password="password123")
    with pytest.raises(HTTPException) as exc_info:
        await service.login(data, bg)
    assert exc_info.value.status_code == 401


async def test_login_unverified_fresh_token_raises_403():
    uow = FakeUnitOfWork()
    user = make_unverified_user(1, "unverified@example.com")
    uow.users._users = [user]
    uow.users._verifications = [make_fresh_verification(1)]
    service = AuthService(uow=uow)
    bg = BackgroundTasks()
    data = UserLoginSchema(email="unverified@example.com", password="password123")
    with pytest.raises(HTTPException) as exc_info:
        await service.login(data, bg)
    assert exc_info.value.status_code == 403


async def test_login_unverified_expired_token_raises_403_and_sends_new():
    uow = FakeUnitOfWork()
    user = make_unverified_user(1, "expired@example.com")
    uow.users._users = [user]
    uow.users._verifications = [make_expired_verification(1)]
    service = AuthService(uow=uow)
    bg = BackgroundTasks()
    data = UserLoginSchema(email="expired@example.com", password="password123")
    with pytest.raises(HTTPException) as exc_info:
        await service.login(data, bg)
    assert exc_info.value.status_code == 403
    # A new verification was created
    assert len(uow.users._verifications) == 2


async def test_verify_email_success():
    uow = FakeUnitOfWork()
    user = make_unverified_user(1, "verify@example.com")
    uow.users._users = [user]
    token = "550e8400-e29b-41d4-a716-446655440003"
    uow.users._verifications = [make_fresh_verification(1, token)]
    service = AuthService(uow=uow)
    await service.verify_email(token)
    # User should be marked as verified
    updated = await uow.users.get_by_id(1)
    assert updated.is_email_verified is True
    # Verification tokens deleted
    assert uow.users._verifications == []


async def test_verify_email_token_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = AuthService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.verify_email("nonexistent-token")
    assert exc_info.value.status_code == 404


async def test_verify_email_expired_token_raises_410():
    uow = FakeUnitOfWork()
    user = make_unverified_user(1, "expired@example.com")
    uow.users._users = [user]
    token = "550e8400-e29b-41d4-a716-446655440004"
    uow.users._verifications = [make_expired_verification(1, token)]
    service = AuthService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.verify_email(token)
    assert exc_info.value.status_code == 410
