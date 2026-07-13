from datetime import date, timedelta

from fastapi import Depends, HTTPException, status, BackgroundTasks

from core.config import settings
from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.schemas.user import (
    UserSchema,
    UserUpdateSchema,
    UserCreateSchema,
    UserCreateInternalSchema,
    UserUpdateInternalSchema,
)
from auth.utils import hash_password, validate_password
from dependencies import get_uow
from emails import send_verification_email
from services.auth_service import AuthService


def _calculate_age(born: date):
    today = date.today()
    # Subtract years, then subtract 1 if today is before the birthday this year
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


class UserService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    # --- User ---

    async def get_user_by_email(self, email: str) -> UserSchema:
        async with self.uow as uow:
            user = await uow.users.get_by_email(email)
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Користувача не знайдено")
            return user

    async def create_user(
        self,
        data: UserCreateSchema,
        role_name: str,
        background_tasks: BackgroundTasks
    ) -> UserSchema:
        async with self.uow as uow:
            role = await uow.users.get_role_by_name(role_name)
            if not role:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Роль не знайдено")

            age = _calculate_age(data.birthday)

            if role_name == settings.roles.student and age < settings.working_info.minimum_student_age:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Студент надто молодий, мінімальний вік: {settings.working_info.minimum_student_age} років",
                )
            elif role_name == settings.roles.instructor and age < settings.working_info.minimum_instructor_age:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Інструктор надто молодий, мінімальний вік: {settings.working_info.minimum_instructor_age} років",
                )

            existing = await uow.users.get_by_email(data.email)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Акаунт із цією електронною поштою вже зареєстровано",
                )
            hashed = hash_password(data.password)
            user_data = UserCreateInternalSchema(
                **data.model_dump(exclude={"password"}),
                hashed_password=hashed,
                is_active=True,
                is_email_verified=False,
                role_id=role.id,
            )
            user = await uow.users.create(user_data)

            token = await AuthService.create_email_verification(uow, user.id)

            background_tasks.add_task(send_verification_email, user.email, user.first_name, token)

            return user

    async def update_user(self, user_id: int, data: UserUpdateSchema) -> UserSchema:
        async with self.uow as uow:
            user = await uow.users.get_by_id(user_id)
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Користувача не знайдено")

            role = await uow.users.get_role_by_id(user.role_id)

            age = _calculate_age(data.birthday)

            if role.name == settings.roles.student and age < settings.working_info.minimum_student_age:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Нова дата народження студента не відповідає вимогам мінімального віку: "
                           f"{settings.working_info.minimum_student_age} років",
                )
            elif role.name == settings.roles.instructor and age < settings.working_info.minimum_instructor_age:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Нова дата народження інструктора не відповідає вимогам мінімального віку: "
                           f"{settings.working_info.minimum_instructor_age} років",
                )

            update_data = UserUpdateInternalSchema(
                **data.model_dump(),
                hashed_password=user.hashed_password,
                is_active=user.is_active,
                is_email_verified=user.is_email_verified,
            )
            return await uow.users.update(user_id, update_data)

    async def update_user_password(self, user_id: int, old_password: str, new_password: str) -> UserSchema:
        async with self.uow as uow:
            user = await uow.users.get_by_id(user_id)
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Користувача не знайдено")
            if not validate_password(old_password, user.hashed_password):
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Старий пароль неправильний")
            hashed = hash_password(new_password)
            update_data = UserUpdateInternalSchema(
                email=user.email,
                first_name=user.first_name,
                last_name=user.last_name,
                patronymic=user.patronymic,
                is_active=user.is_active,
                is_email_verified=user.is_email_verified,
                birthday=user.birthday,
                hashed_password=hashed,
            )
            return await uow.users.update(user_id, update_data)

