from datetime import date

from fastapi import Depends, HTTPException, status

from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.config import settings
from core.schemas.user import UserSchema
from core.schemas.instructor import InstructorsPaginatedSchema, InstructorDetailsSchema
from core.schemas.instructor_category_transmission import (
    InstructorCategoryTransmissionSchema,
    InstructorCategoryTransmissionCreateSchema,
)
from dependencies import get_uow


def _calculate_age(born: date):
    today = date.today()
    # Subtract years, then subtract 1 if today is before the birthday this year
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


class InstructorService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    async def get_all_instructors(self) -> list[UserSchema]:
        async with self.uow as uow:
            role = await uow.users.get_role_by_name(settings.roles.instructor)
            if not role:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Роль інструктора не налаштована"
                )
            return await uow.users.get_all_verified_by_role_id(role.id)

    async def get_instructors_paginated(
        self,
        search: str | None,
        category_id: int | None,
        transmission_id: int | None,
        sort_by: str,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> InstructorsPaginatedSchema:
        async with self.uow as uow:
            role = await uow.users.get_role_by_name(settings.roles.instructor)

            instructors, total = await uow.users.get_instructors_paginated(
                instructor_role_id=role.id,
                search=search,
                category_id=category_id,
                transmission_id=transmission_id,
                sort_by=sort_by,
                sort_order=sort_order,
                page_size=page_size,
                page_number=page_number,
            )
            return InstructorsPaginatedSchema(instructors=instructors, total_instructors=total)

    async def get_instructors_by_category(
        self,
        category_id: int,
    ) -> list[UserSchema]:
        async with self.uow as uow:
            role = await uow.users.get_role_by_name(settings.roles.instructor)
            if not role:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Роль інструктора не налаштована",
                )
            return await uow.users.get_instructors_by_category(
                instructor_role_id=role.id,
                category_id=category_id,
            )

    async def get_instructors_by_qualification(
        self,
        category_id: int,
        transmission_id: int,
    ) -> list[UserSchema]:
        async with self.uow as uow:
            role = await uow.users.get_role_by_name(settings.roles.instructor)
            if not role:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Роль інструктора не налаштована",
                )
            return await uow.users.get_instructors_by_qualification(
                instructor_role_id=role.id,
                category_id=category_id,
                transmission_id=transmission_id,
            )

    async def get_instructor_details(self, instructor_id: int) -> InstructorDetailsSchema:
        async with self.uow as uow:
            user = await uow.users.get_by_id(instructor_id)
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Користувача не знайдено")
            role = await uow.users.get_role_by_name(settings.roles.instructor)
            if user.role_id != role.id:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Інструктора не знайдено")

            result = await uow.users.get_instructor_with_qualifications(instructor_id)

            return result

    async def add_qualification(
        self,
        instructor_id: int,
        category_id: int,
        transmission_id: int,
    ) -> InstructorCategoryTransmissionSchema:
        async with self.uow as uow:
            user = await uow.users.get_by_id(instructor_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Інструктора не знайдено"
                )
            ct = await uow.category_transmissions.get_by_ids(category_id, transmission_id)
            if not ct:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Комбінацію категорія-трансмісія не знайдено",
                )

            age = _calculate_age(user.birthday)
            category = await uow.category_transmissions.get_category_by_id(category_id)

            if age < category.age_to_get:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Інструктор надто молодий, мінімальний вік: {category.age_to_get} років",
                )

            existing = await uow.category_transmissions.get_instructor_qualification(
                instructor_id, category_id, transmission_id
            )
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Цю кваліфікацію вже присвоєно цьому інструктору",
                )
            data = InstructorCategoryTransmissionCreateSchema(
                instructor_id=instructor_id,
                category_id=category_id,
                transmission_id=transmission_id,
            )
            return await uow.category_transmissions.create_instructor_qualification(data)

    async def remove_qualification(
        self,
        instructor_id: int,
        category_id: int,
        transmission_id: int,
    ) -> None:
        async with self.uow as uow:
            deleted = await uow.category_transmissions.delete_instructor_qualification(
                instructor_id, category_id, transmission_id
            )
            if not deleted:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Кваліфікацію не знайдено"
                )

