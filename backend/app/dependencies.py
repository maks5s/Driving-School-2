from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt import InvalidTokenError

from core.config import settings
from core.schemas.user import UserSchema
from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.unit_of_work.sqlalchemy_uow import SQLAlchemyUnitOfWork
from auth import utils as auth_utils

http_bearer = HTTPBearer()


def get_uow() -> AbstractUnitOfWork:
    return SQLAlchemyUnitOfWork()


async def get_current_token_payload(
    credentials: HTTPAuthorizationCredentials = Depends(http_bearer)
):
    token = credentials.credentials
    try:
        payload = auth_utils.decode_jwt(token)
    except InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Недійсний токен')

    return payload


async def get_current_user(
    uow: AbstractUnitOfWork = Depends(get_uow),
    payload: dict = Depends(get_current_token_payload),
) -> UserSchema:
    try:
        user_id = int(payload["sub"])
    except (KeyError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недійсний токен",
        )
    async with uow:
        user = await uow.users.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Користувача не знайдено",
            )
        return user


async def get_current_verified_user(
    uow: AbstractUnitOfWork = Depends(get_uow),
    user: UserSchema = Depends(get_current_user),
) -> UserSchema:
    if not user.is_email_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Акаунт користувача не підтверджено",
        )

    return user


NoPermissionsException = HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="У вас немає прав для виконання цієї операції",
)


async def get_current_admin_or_instructor_user(
    uow: AbstractUnitOfWork = Depends(get_uow),
    user: UserSchema = Depends(get_current_verified_user),
) -> UserSchema:
    async with uow:
        admin_role = await uow.users.get_role_by_name(settings.roles.admin)
        instructor_role = await uow.users.get_role_by_name(settings.roles.instructor)
        ids = [admin_role.id, instructor_role.id]
        if user.role_id not in ids:
            raise NoPermissionsException
        return user


async def get_current_admin_or_student_user(
    uow: AbstractUnitOfWork = Depends(get_uow),
    user: UserSchema = Depends(get_current_verified_user),
) -> UserSchema:
    async with uow:
        admin_role = await uow.users.get_role_by_name(settings.roles.admin)
        student_role = await uow.users.get_role_by_name(settings.roles.student)
        ids = [admin_role.id, student_role.id]
        if user.role_id not in ids:
            raise NoPermissionsException
        return user


async def get_current_admin_user(
    uow: AbstractUnitOfWork = Depends(get_uow),
    user: UserSchema = Depends(get_current_verified_user),
) -> UserSchema:
    async with uow:
        role = await uow.users.get_role_by_name(settings.roles.admin)
        if user.role_id != role.id:
            raise NoPermissionsException
        return user


async def get_current_student_user(
    uow: AbstractUnitOfWork = Depends(get_uow),
    user: UserSchema = Depends(get_current_verified_user),
) -> UserSchema:
    async with uow:
        role = await uow.users.get_role_by_name(settings.roles.student)
        if user.role_id != role.id:
            raise NoPermissionsException
        return user


async def get_current_instructor_user(
    uow: AbstractUnitOfWork = Depends(get_uow),
    user: UserSchema = Depends(get_current_verified_user),
) -> UserSchema:
    async with uow:
        role = await uow.users.get_role_by_name(settings.roles.instructor)
        if user.role_id != role.id:
            raise NoPermissionsException
        return user
