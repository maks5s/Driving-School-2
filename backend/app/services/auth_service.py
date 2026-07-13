import uuid
from datetime import datetime, timezone, timedelta

from fastapi import Depends, HTTPException, status, BackgroundTasks

from core.config import settings
from core.schemas.token import TokenInfo
from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.schemas.user import (
    UserUpdateInternalSchema,
    UserLoginSchema,
)
from core.schemas.email_verification import EmailVerificationCreateSchema
from auth.utils import encode_jwt, validate_password
from dependencies import get_uow
from emails import send_verification_email


class AuthService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    async def login(self, data: UserLoginSchema, background_tasks: BackgroundTasks) -> TokenInfo:
        async with self.uow as uow:
            user = await uow.users.get_by_email(data.email)
            if not user or not validate_password(data.password, user.hashed_password):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Неправильний email або пароль",
                )
            if not user.is_email_verified:
                last_verification = await uow.users.get_last_verification_by_user(user.id)
                now = datetime.now()
                expiration_time = last_verification.issue_at + timedelta(
                    hours=settings.auth_jwt.verification_token_expire_hours
                )
                if now > expiration_time:
                    token = await self.create_email_verification(uow, user.id)

                    background_tasks.add_task(send_verification_email, user.email, user.first_name, token)

                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Вам надіслано новий лист підтвердження, перевірте пошту для підтвердження реєстрації"
                    )
                else:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Акаунт не підтверджено, перевірте пошту для підтвердження реєстрації",
                    )

            role = await uow.users.get_role_by_id(user.role_id)
            role_name = role.name if role else ""
            token = encode_jwt({
                "sub": str(user.id),
                "email": user.email,
                "role": role_name,
            })
            return TokenInfo(
                access_token=token,
                token_type=settings.auth_jwt.token_type,
            )

    @staticmethod
    async def create_email_verification(uow: AbstractUnitOfWork, user_id: int) -> str:
        token = str(uuid.uuid4())
        verification_data = EmailVerificationCreateSchema(
            user_id=user_id,
            token=token,
            issue_at=datetime.now(),
        )
        await uow.users.create_verification(verification_data)
        return token

    async def verify_email(self, token: str) -> None:
        async with self.uow as uow:
            verification = await uow.users.get_verification_by_token(token)
            if not verification:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Токен підтвердження не знайдено",
                )
            user = await uow.users.get_by_id(verification.user_id)
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Користувача не знайдено")

            now = datetime.now()
            expiration_time = verification.issue_at + timedelta(
                hours=settings.auth_jwt.verification_token_expire_hours
            )
            if now > expiration_time:
                raise HTTPException(
                    status_code=status.HTTP_410_GONE,
                    detail=f"Термін дії токену закінчився (ліміт {settings.auth_jwt.verification_token_expire_hours} "
                           f"год вичерпано). Спробуйте увійти в акаунт, щоб отримати новий лист підтвердження"
                )
            else:
                update_data = UserUpdateInternalSchema(
                    email=user.email,
                    first_name=user.first_name,
                    last_name=user.last_name,
                    patronymic=user.patronymic,
                    is_active=user.is_active,
                    is_email_verified=True,
                    birthday=user.birthday,
                    hashed_password=user.hashed_password,
                )
                await uow.users.update(user.id, update_data)
                await uow.users.delete_verifications_by_user(user.id)
