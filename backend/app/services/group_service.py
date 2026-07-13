from datetime import date as dt

from fastapi import Depends, HTTPException, status

from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.enums import GroupStudyStatus
from core.config import settings
from core.schemas.group import GroupSchema, GroupCreateInternalSchema, GroupUpdateSchema, GroupCreateSchema, GroupsPaginatedSchema, GroupDetailsSchema
from core.schemas.practice_group_study import (
    PracticeGroupStudyCreateSchema,
)
from dependencies import get_uow


class GroupService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    # --- Group ---

    async def get_all_groups(self) -> list[GroupSchema]:
        async with self.uow as uow:
            return await uow.groups.get_all()

    async def get_group_by_id(self, group_id: int) -> GroupSchema:
        async with self.uow as uow:
            group = await uow.groups.get_by_id(group_id)
            if not group:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Групу не знайдено")
            return group

    async def get_groups_paginated(
        self,
        search: str | None,
        category_id: int | None,
        study_status: GroupStudyStatus | None,
        only_without_schedule: bool,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> GroupsPaginatedSchema:
        async with self.uow as uow:
            groups, total = await uow.groups.get_groups_paginated(
                search=search,
                category_id=category_id,
                study_status=study_status,
                only_without_schedule=only_without_schedule,
                sort_order=sort_order,
                page_size=page_size,
                page_number=page_number,
            )
            return GroupsPaginatedSchema(groups=groups, total_groups=total)

    async def get_group_details(self, group_id: int) -> GroupDetailsSchema:
        async with self.uow as uow:
            result = await uow.groups.get_group_with_practice_studies(group_id)
            if not result:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Групу не знайдено")
            return result

    async def get_created_groups_by_category_and_transmission(
        self, category_id: int, transmission_id: int
    ) -> list[GroupSchema]:
        async with self.uow as uow:
            return await uow.groups.get_created_by_category_and_transmission(
                category_id=category_id,
                transmission_id=transmission_id,
            )

    async def create_group(self, data: GroupCreateSchema) -> GroupSchema:
        async with self.uow as uow:
            instructor = await uow.users.get_by_id(data.instructor_id)
            if not instructor:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Інструктора не знайдено"
                )
            instructor_role = await uow.users.get_role_by_id(instructor.role_id)
            if not instructor_role or instructor_role.name != settings.roles.instructor:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Призначений користувач не є інструктором",
                )
            category = await uow.category_transmissions.get_category_by_id(data.category_id)
            if not category:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Категорію не знайдено"
                )
            if len(data.transmission_ids) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="Виберіть хоча б 1 тип трансмісії"
                )
            transmissions = await uow.category_transmissions.get_all_transmissions()
            transmission_ids = set(data.transmission_ids)
            existing_transmission_ids = set([item.id for item in transmissions])
            if not transmission_ids.issubset(existing_transmission_ids):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Тип трансмісії не знайдено"
                )
            existing = await uow.groups.get_by_name(data.name.lower())
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Група з такою назвою вже існує",
                )
            max_cabinet_capacity = await uow.cabinets.get_max_active_capacity()
            if max_cabinet_capacity is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Немає активних аудиторій",
                )
            if data.max_students > max_cabinet_capacity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Максимальна кількість студентів не може перевищувати місткість найбільшої активної аудиторії ({max_cabinet_capacity})",
                )
            group_data = GroupCreateInternalSchema(
                name=data.name,
                instructor_id=data.instructor_id,
                category_id=data.category_id,
                created_date=dt.today(),
                study_status=GroupStudyStatus.CREATED,
                theory_lessons_amount=category.theory_lessons_amount,
                theory_lesson_duration=category.theory_lesson_duration,
                max_students=data.max_students,
            )
            group = await uow.groups.create(group_data)

            category_transmissions = await uow.category_transmissions.get_all_by_category(data.category_id)
            category_transmissions = [i for i in category_transmissions if i.transmission_id in transmission_ids]
            for c_t in category_transmissions:
                practice_study_data = PracticeGroupStudyCreateSchema(
                    group_id=group.id,
                    transmission_id=c_t.transmission_id,
                    practice_lessons_amount=c_t.practice_lessons_amount,
                    practice_lesson_duration=c_t.practice_lesson_duration
                )
                practice_study = await uow.groups.create_practice_study(practice_study_data)

            return group

    async def update_group(self, group_id: int, data: GroupUpdateSchema) -> GroupSchema:
        async with self.uow as uow:
            group = await uow.groups.get_by_id(group_id)
            if not group:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Групу не знайдено"
                )
            group_with_name = await uow.groups.get_by_name(data.name.lower())
            if group.name.lower() != data.name.lower() and group_with_name is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Група з такою назвою вже існує"
                )
            if data.instructor_id != group.instructor_id:
                instructor = await uow.users.get_by_id(data.instructor_id)
                if not instructor:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND, detail="Інструктора не знайдено"
                    )
                instructor_role = await uow.users.get_role_by_id(instructor.role_id)
                if not instructor_role or instructor_role.name != settings.roles.instructor:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Призначений користувач не є інструктором",
                    )
            if group.study_status == GroupStudyStatus.FINISHED:
                if data.instructor_id != group.instructor_id:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Завершена група: можна змінити лише назву",
                    )
                if data.study_status != GroupStudyStatus.FINISHED:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Завершена група: можна змінити лише назву",
                    )
                if data.max_students is not None:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Завершена група: можна змінити лише назву",
                    )

            if group.study_status == GroupStudyStatus.CREATED and data.study_status != GroupStudyStatus.CREATED:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Статус групи 'створено' змінюється автоматично при підтвердженні розкладу",
                )
            if data.study_status == GroupStudyStatus.CREATED and group.study_status != GroupStudyStatus.CREATED:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Статус навчання групи не може бути змінено на 'створено'",
                )
            if data.study_status == GroupStudyStatus.FINISHED:
                schedules = await uow.group_schedules.get_all_by_group(group_id)
                max_date = (max(schedules, key=lambda sch: sch.date)).date
                if max_date >= dt.today():
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Група ще не завершила навчання (останнє заняття {max_date})",
                    )

            if data.max_students is not None:
                if group.study_status != GroupStudyStatus.CREATED:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Максимальна кількість студентів може бути змінена лише поки група має статус 'створено'",
                    )
                current_count = await uow.groups.count_students_by_group(group_id)
                if data.max_students < current_count:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Максимальна кількість студентів не може бути меншою за поточну кількість студентів у групі ({current_count})",
                    )
                max_cabinet_capacity = await uow.cabinets.get_max_active_capacity()
                if max_cabinet_capacity is None:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Немає активних аудиторій",
                    )
                if data.max_students > max_cabinet_capacity:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Максимальна кількість студентів не може перевищувати місткість найбільшої активної аудиторії ({max_cabinet_capacity})",
                    )

            return await uow.groups.update(group_id, data)

