from datetime import date, timedelta

from fastapi import Depends, HTTPException, status, BackgroundTasks

from core.config import settings
from core.schemas.student import StudentsPaginatedSchema, StudentDetailsSchema
from core.schemas.study_request import StudyRequestsPaginatedSchema
from core.schemas.user import UserSchema
from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.enums import StudyRequestStatus, GroupStudyStatus
from core.schemas.study_request import (
    StudyRequestSchema,
    StudyRequestCreateSchema,
    StudyRequestUpdateSchema,
)
from core.schemas.study_plan import (
    StudyPlanSchema,
    StudyPlanCreateSchema,
    StudyPlanUpdateSchema,
)
from dependencies import get_uow
from emails import send_request_accepted_email, send_request_rejected_email


def _calculate_age(born: date):
    today = date.today()
    # Subtract years, then subtract 1 if today is before the birthday this year
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


class StudentService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    async def get_all_students(self) -> list[UserSchema]:
        async with self.uow as uow:
            role = await uow.users.get_role_by_name(settings.roles.student)
            if not role:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Роль студента не налаштована"
                )
            return await uow.users.get_all_verified_by_role_id(role.id)

    async def get_students_paginated(
        self,
        search: str | None,
        category_id: int | None,
        transmission_id: int | None,
        is_studying: bool | None,
        only_without_schedule: bool,
        sort_by: str,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> StudentsPaginatedSchema:
        async with self.uow as uow:
            role = await uow.users.get_role_by_name(settings.roles.student)
            if not role:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Роль студента не налаштована"
                )
            students, total = await uow.students.get_students_paginated(
                student_role_id=role.id,
                search=search,
                category_id=category_id,
                transmission_id=transmission_id,
                is_studying=is_studying,
                only_without_schedule=only_without_schedule,
                sort_by=sort_by,
                sort_order=sort_order,
                page_size=page_size,
                page_number=page_number,
            )
            return StudentsPaginatedSchema(students=students, total_students=total)

    async def get_student_details(self, student_id: int) -> StudentDetailsSchema:
        async with self.uow as uow:
            user = await uow.users.get_by_id(student_id)
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Користувача не знайдено")
            role = await uow.users.get_role_by_name(settings.roles.student)
            if user.role_id != role.id:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Студента не знайдено")

            result = await uow.students.get_student_with_plans(student_id)

            return result

    # --- Study Request ---

    async def get_requests_paginated(
        self,
        request_status: StudyRequestStatus | None,
        page_size: int,
        page_number: int,
    ) -> StudyRequestsPaginatedSchema:
        async with self.uow as uow:
            items, total = await uow.students.get_requests_paginated(
                request_status=request_status,
                page_size=page_size,
                page_number=page_number,
            )
            return StudyRequestsPaginatedSchema(study_requests=items, total_study_requests=total)

    async def get_requests_by_student(self, student_id: int) -> list[StudyRequestSchema]:
        async with self.uow as uow:
            student = await uow.users.get_by_id(student_id)
            if not student:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Студента не знайдено"
                )
            return await uow.students.get_requests_by_student(student_id)

    async def create_request(self, data: StudyRequestCreateSchema) -> StudyRequestSchema:
        async with self.uow as uow:
            student = await uow.users.get_by_id(data.student_id)
            if not student:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Студента не знайдено"
                )
            ct = await uow.category_transmissions.get_by_ids(data.category_id, data.transmission_id)
            if not ct or not ct.is_active:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Комбінацію категорія-трансмісія не знайдено або вона не активна",
                )
            category = await uow.category_transmissions.get_category_by_id(data.category_id)
            if category.age_to_get > _calculate_age(student.birthday):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Студент надто молодий",
                )
            existing_pending = await uow.students.get_pending_request_by_student(data.student_id)
            if existing_pending:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Студент вже має заявку в обробці",
                )
            existing_accepted = await uow.students.get_accepted_request_by_student_category_transmission(
                data.student_id,
                data.category_id,
                data.transmission_id
            )
            if existing_accepted:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Прийнята заявка для цієї комбінації категорія-трансмісія вже існує",
                )
            not_finished_plan = await uow.students.get_not_finished_plan_by_student(data.student_id)
            if not_finished_plan:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Студент вже навчається",
                )

            return await uow.students.create_request(data)

    async def update_request(
        self,
        request_id: int,
        data: StudyRequestUpdateSchema,
        background_tasks: BackgroundTasks,
        group_id: int | None = None,
    ) -> StudyRequestSchema:
        async with self.uow as uow:
            request = await uow.students.get_request_by_id(request_id)
            if not request:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Заявку на навчання не знайдено"
                )
            if group_id is not None:
                group = await uow.groups.get_by_id(group_id)
                if group.category_id != request.category_id:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST, detail="Обрана група не навчається за цією категорією"
                    )
                practice_study = await uow.groups.get_practice_study_by_ids(group_id, request.transmission_id)
                if not practice_study:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Обрана група не навчається за цим типом трансмісії"
                    )
            if data.request_status == StudyRequestStatus.PENDING:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="Статус заявки не може бути змінено на 'в обробці'"
                )
            elif data.request_status == StudyRequestStatus.ACCEPTED and group_id is not None:
                current_count = await uow.groups.count_students_by_group(group_id)
                if current_count >= group.max_students:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="У групі немає вільних місць",
                    )
                plan = await self.create_plan(
                    uow,
                    StudyPlanCreateSchema(
                        student_id=request.student_id,
                        category_id=request.category_id,
                        transmission_id=request.transmission_id,
                        group_id=group_id,
                        passed_theory=False,
                        passed_practice=False
                    )
                )
                student = await uow.users.get_by_id(request.student_id)
                ct = await uow.category_transmissions.get_category_transmission_details(
                    request.category_id, request.transmission_id
                )
                background_tasks.add_task(
                    send_request_accepted_email,
                    student.email,
                    student.first_name,
                    ct.category_transmission_name,
                    group.name,
                )
            elif data.request_status == StudyRequestStatus.REJECTED:
                student = await uow.users.get_by_id(request.student_id)
                ct = await uow.category_transmissions.get_category_transmission_details(
                    request.category_id, request.transmission_id
                )
                background_tasks.add_task(
                    send_request_rejected_email,
                    student.email,
                    student.first_name,
                    ct.category_transmission_name,
                )
            else:
                ...

            return await uow.students.update_request(request_id, data)

    # --- Study Plan ---

    async def get_plan_by_student_category_transmission(
        self,
        student_id: int,
        category_id: int,
        transmission_id: int
    ) -> StudyPlanSchema:
        async with self.uow as uow:
            plan = await uow.students.get_plan_by_student_category_transmission(
                student_id,
                category_id,
                transmission_id,
            )
            if not plan:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Навчальний план не знайдено"
                )
            return plan

    @staticmethod
    async def create_plan(uow: AbstractUnitOfWork, data: StudyPlanCreateSchema) -> StudyPlanSchema:
        group = await uow.groups.get_by_id(data.group_id)
        if not group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Групу не знайдено"
            )
        if not group.study_status == GroupStudyStatus.CREATED:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Група вже навчається"
            )
        return await uow.students.create_plan(data)

    async def update_plan(self, plan_id: int, data: StudyPlanUpdateSchema) -> StudyPlanSchema:
        async with (self.uow as uow):
            plan = await uow.students.get_plan_by_id(plan_id)
            if not plan:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Навчальний план не знайдено"
                )
            group = await uow.groups.get_by_id(plan.group_id)
            if not group.study_status == GroupStudyStatus.FINISHED:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Група ще не завершила навчання"
                )
            if plan.passed_practice is True:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Студент вже завершив навчання за цим планом"
                )
            if plan.passed_theory is True and data.passed_theory is False:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Студент вже склав теорію"
                )
            if plan.passed_theory is False and data.passed_practice is True:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Студент не може скласти практику до теорії"
                )
            existing_pr = await uow.practice_schedules.get_last_practice_schedule_by_student_category_transmission(
                plan.student_id,
                plan.category_id,
                plan.transmission_id
            )
            if data.passed_practice is True and (existing_pr is None or existing_pr.date >= date.today()):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Студент ще не завершив практичне навчання"
                )
            return await uow.students.update_plan(plan_id, data)

