from datetime import date, datetime, time, timedelta

from fastapi import Depends, HTTPException, status

from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.config import settings
from core.enums import GroupStudyStatus
from core.schemas.cabinet import CabinetSchema
from core.schemas.group_schedule import (
    GenerateGroupScheduleSchema,
    GroupTimeSlotSchema,
    GroupTimeSlotScheduleViewSchema,
    GroupScheduleUpdateSchema,
    GroupScheduleSchema,
    GroupScheduleCreateSchema,
    GetGroupScheduleParametersSchema,
    FreeGroupScheduleParametersSchema,
)
from core.schemas.user import UserReadSchema
from dependencies import get_uow
from schedule_generators.group_schedule import (
    generate_group_time_slots,
    generate_group_schedule as _lp_generate,
)

_DUMMY_DATE = date(2000, 1, 1)


def _time_add(t: time, delta: timedelta) -> time | None:
    result_dt = datetime.combine(_DUMMY_DATE, t) + delta
    if result_dt.date() != _DUMMY_DATE:
        return None
    return result_dt.time()


def _overlaps(start1: time, end1: time, start2: time, end2: time) -> bool:
    return start1 < end2 and end1 > start2


class GroupScheduleService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    async def generate_group_schedule(
        self, data: GenerateGroupScheduleSchema
    ) -> list[GroupTimeSlotScheduleViewSchema]:
        async with self.uow as uow:
            today = date.today()
            if data.start_date <= today:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Неправильна дата: початкова дата не має бути раніше завтрішнього дня ({today + timedelta(days=1)})",
                )
            if data.start_date > data.end_date:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Неправильна дата: кінцева дата не має бути раніше початкової ({data.start_date})",
                )

            group = await uow.groups.get_by_id(data.group_id)
            if not group:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Групу не знайдено")

            existing = await uow.group_schedules.get_all_by_group(data.group_id)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Група вже має розклад",
                )

            current_students = await uow.groups.count_students_by_group(data.group_id)
            active_cabinets = await uow.cabinets.get_all_active()
            active_cabinets = [c for c in active_cabinets if c.capacity >= current_students]
            if not active_cabinets:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Немає активних аудиторій з достатньою місткістю для групи",
                )
            cabinet_ids = [c.id for c in active_cabinets]

            group_existing = await uow.group_schedules.get_by_instructor_and_cabinets_in_date_range(
                data.start_date, data.end_date, group.instructor_id, cabinet_ids
            )
            practice_existing = await uow.practice_schedules.get_by_instructor_in_date_range(
                data.start_date, data.end_date, group.instructor_id
            )

            try:
                time_slots = await generate_group_time_slots(
                    start_date=data.start_date,
                    end_date=data.end_date,
                    working_start_time=settings.working_info.working_start_time,
                    working_end_time=settings.working_info.working_end_time,
                    schedule_duration=group.theory_lesson_duration,
                    instructor_id=group.instructor_id,
                    cabinet_ids=cabinet_ids,
                    include_weekends=data.include_weekends,
                    group_existing=group_existing,
                    practice_existing=practice_existing,
                )
                selected_slots = _lp_generate(
                    time_slots=time_slots,
                    schedule_count=group.theory_lessons_amount,
                    schedules_per_day=data.schedules_per_day,
                )
            except ValueError as e:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Не вдалося згенерувати розклад: спробуйте ширший діапазон дат або більше занять на день"
                )

            if len(selected_slots) != group.theory_lessons_amount:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"Не вдалося згенерувати необхідну кількість занять: "
                        f"очікувалося {group.theory_lessons_amount}, отримано {len(selected_slots)}"
                    ),
                )

            cabinets_map = {c.id: c for c in active_cabinets}
            instructor = await uow.users.get_by_id(group.instructor_id)
            instructor_view = UserReadSchema.model_validate(instructor)

            return [
                GroupTimeSlotScheduleViewSchema(
                    date=slot.date,
                    start_time=slot.start_time,
                    end_time=slot.end_time,
                    cabinet=CabinetSchema.model_validate(cabinets_map[slot.cabinet_id]),
                    instructor=instructor_view,
                )
                for slot in selected_slots
            ]

    async def confirm_group_schedule(
        self, group_id: int, data: list[GroupTimeSlotSchema]
    ) -> list[GroupScheduleSchema]:
        async with self.uow as uow:
            group = await uow.groups.get_by_id(group_id)
            if not group:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Групу не знайдено")

            existing_check = await uow.group_schedules.get_all_by_group(group.id)
            if existing_check:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Група вже має підтверджений груповий розклад",
                )

            if len(data) != group.theory_lessons_amount:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Очікувалося {group.theory_lessons_amount} занять, отримано {len(data)}",
                )

            duration_delta = timedelta(
                hours=group.theory_lesson_duration.hour,
                minutes=group.theory_lesson_duration.minute,
                seconds=group.theory_lesson_duration.second,
            )

            current_students = await uow.groups.count_students_by_group(group_id)
            cabs = await uow.cabinets.get_all_active()
            active_cabinet_ids = {c.id for c in cabs}
            capacity_cabinet_ids = {c.id for c in cabs if c.capacity >= current_students}

            role = await uow.users.get_role_by_name(settings.roles.instructor)
            ins = await uow.users.get_all_active_by_role_id(role.id)
            instructors = {i.id for i in ins}

            start_date = None
            end_date = None

            for slot in data:
                self._validate_slot_times(slot.start_time, slot.end_time, duration_delta)

                if slot.cabinet_id not in active_cabinet_ids:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Аудиторію {slot.cabinet_id} не знайдено або вона не активна",
                    )
                if slot.cabinet_id not in capacity_cabinet_ids:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Аудиторія {slot.cabinet_id} має недостатню місткість для поточної кількості студентів групи",
                    )

                if slot.instructor_id not in instructors:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Інструктора {slot.instructor_id} не знайдено або він не активний",
                    )

                if start_date is None:
                    start_date = slot.date
                    end_date = slot.date
                else:
                    start_date = min(start_date, slot.date)
                    end_date = max(end_date, slot.date)

            # Check conflicts within the submitted list
            for i in range(len(data)):
                for j in range(i + 1, len(data)):
                    a, b = data[i], data[j]
                    if a.date == b.date and _overlaps(a.start_time, a.end_time, b.start_time, b.end_time):
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail="Подані заняття мають конфлікти в часі",
                        )

            slot_cabinet_ids = {i.cabinet_id for i in data}
            cabinet_existing_group_schedules = {}
            for cab_id in slot_cabinet_ids:
                cabinet_existing_group_schedules[cab_id] = await uow.group_schedules.get_by_cabinet_in_date_range(
                    start_date, end_date, cab_id
                )

            slot_instructor_ids = {i.instructor_id for i in data}
            instructor_existing_group_schedules = {}
            instructor_existing_practice_schedules = {}
            for i_id in slot_instructor_ids:
                instructor_existing_group_schedules[i_id] = await uow.group_schedules.get_by_instructor_in_date_range(
                    start_date, end_date, i_id
                )
                instructor_existing_practice_schedules[i_id] = await uow.practice_schedules.get_by_instructor_in_date_range(
                    start_date, end_date, i_id
                )

            # Check conflicts with existing schedules
            for slot in data:
                for s in cabinet_existing_group_schedules[slot.cabinet_id]:
                    if s.date == slot.date and _overlaps(slot.start_time, slot.end_time, s.start_time, s.end_time):
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail=f"Аудиторія {slot.cabinet_id} вже зайнята {slot.date} о {slot.start_time}",
                        )

                for s in instructor_existing_group_schedules[slot.instructor_id]:
                    if s.date == slot.date and _overlaps(slot.start_time, slot.end_time, s.start_time, s.end_time):
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail=f"Інструктор {slot.instructor_id} вже має "
                                   f"груповий розклад {slot.date} о {slot.start_time}",
                        )

                for s in instructor_existing_practice_schedules[slot.instructor_id]:
                    if s.date == slot.date and _overlaps(slot.start_time, slot.end_time, s.start_time, s.end_time):
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail=f"Інструктор {slot.instructor_id} вже має "
                                   f"практичний розклад {slot.date} о {slot.start_time}",
                        )

            created = []
            for slot in data:
                created.append(
                    await uow.group_schedules.create(
                        GroupScheduleCreateSchema(
                            group_id=group_id,
                            date=slot.date,
                            start_time=slot.start_time,
                            end_time=slot.end_time,
                            cabinet_id=slot.cabinet_id,
                            instructor_id=slot.instructor_id,
                        )
                    )
                )

            if group.study_status == GroupStudyStatus.CREATED:
                await uow.groups.update_study_status(group_id, GroupStudyStatus.STUDYING)

            return created

    async def get_schedule_by_id(self, schedule_id: int) -> GroupScheduleSchema:
        async with self.uow as uow:
            group_schedule = await uow.group_schedules.get_by_id(schedule_id)
            if not group_schedule:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Розклад групи не знайдено")

            return group_schedule

    async def get_free_schedule_parameters(
        self, group_id: int, data: GetGroupScheduleParametersSchema, schedule_id: int | None = None
    ) -> FreeGroupScheduleParametersSchema:
        async with self.uow as uow:
            group = await uow.groups.get_by_id(group_id)
            if not group:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Групу не знайдено")

            if data.other_schedules is not None and len(data.other_schedules) != group.theory_lessons_amount - 1:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"other_schedules має містити рівно {group.theory_lessons_amount - 1} елементи",
                )

            duration_delta = timedelta(
                hours=group.theory_lesson_duration.hour,
                minutes=group.theory_lesson_duration.minute,
                seconds=group.theory_lesson_duration.second,
            )
            other = data.other_schedules or []

            existing_group_on_date = await uow.group_schedules.get_all_by_date(data.date)
            existing_practice_on_date = await uow.practice_schedules.get_all_by_date(data.date)

            # --- Free start times ---
            free_start_times: list[time] = []
            current = settings.working_info.working_start_time
            while True:
                slot_end = _time_add(current, duration_delta)
                if slot_end is None or slot_end > settings.working_info.working_end_time:
                    break
                is_free = True
                if data.cabinet_id is not None:
                    is_free = self._is_cabinet_free(
                        data.cabinet_id, schedule_id, data.date, current, slot_end, existing_group_on_date, other
                    )
                if is_free and data.instructor_id is not None:
                    is_free = self._is_instructor_free(
                        data.instructor_id, schedule_id, data.date, current, slot_end,
                        existing_group_on_date, existing_practice_on_date, other,
                    )
                if is_free:
                    is_free = self._is_group_free(
                        group.id, schedule_id, data.date, current, slot_end, existing_group_on_date, other
                    )
                if is_free:
                    free_start_times.append(current)
                current = slot_end

            # --- Free cabinets ---
            current_students = await uow.groups.count_students_by_group(group_id)
            active_cabinets = await uow.cabinets.get_all_active()
            active_cabinets = [c for c in active_cabinets if c.capacity >= current_students]
            if data.start_time is not None:
                end_time = _time_add(data.start_time, duration_delta)
                if end_time is None:
                    end_time = settings.working_info.working_end_time
                active_cabinets = [
                    c for c in active_cabinets
                    if self._is_cabinet_free(c.id, schedule_id, data.date, data.start_time, end_time, existing_group_on_date, other)
                ]

            # --- Free instructors (active + have group's category) ---
            role = await uow.users.get_role_by_name(settings.roles.instructor)
            eligible = await uow.users.get_all_active_by_role_id(role.id)

            category_eligible = []
            for instructor in eligible:
                qualifications = await uow.category_transmissions.get_instructor_qualifications(instructor.id)
                if any(q.category_id == group.category_id for q in qualifications):
                    category_eligible.append(instructor)

            if data.start_time is not None:
                end_time = _time_add(data.start_time, duration_delta)
                if end_time is None:
                    end_time = settings.working_info.working_end_time
                category_eligible = [
                    i for i in category_eligible
                    if self._is_instructor_free(
                        i.id, schedule_id, data.date, data.start_time, end_time,
                        existing_group_on_date, existing_practice_on_date, other,
                    )
                ]

            return FreeGroupScheduleParametersSchema(
                start_times=free_start_times,
                cabinets=[CabinetSchema.model_validate(c) for c in active_cabinets],
                instructors=[UserReadSchema.model_validate(i) for i in category_eligible],
            )

    async def update_schedule(
        self, group_schedule_id: int, data: GroupScheduleUpdateSchema
    ) -> GroupScheduleSchema:
        async with self.uow as uow:
            schedule = await uow.group_schedules.get_by_id(group_schedule_id)
            if not schedule:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Розклад групи не знайдено"
                )

            tomorrow = date.today() + timedelta(days=1)
            if schedule.date != data.date and data.date < tomorrow:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Нова дата розкладу має бути не раніше завтрашнього дня",
                )

            group = await uow.groups.get_by_id(schedule.group_id)
            duration_delta = timedelta(
                hours=group.theory_lesson_duration.hour,
                minutes=group.theory_lesson_duration.minute,
                seconds=group.theory_lesson_duration.second,
            )
            self._validate_slot_times(data.start_time, data.end_time, duration_delta)

            cabinet = await uow.cabinets.get_by_id(data.cabinet_id)
            if not cabinet:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Аудиторію не знайдено")
            if not cabinet.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Аудиторія не активна")
            current_students = await uow.groups.count_students_by_group(schedule.group_id)
            if cabinet.capacity < current_students:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Аудиторія має недостатню місткість для поточної кількості студентів групи",
                )

            instructor = await uow.users.get_by_id(data.instructor_id)
            if not instructor:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Інструктора не знайдено")
            if not instructor.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Інструктор не активний")

            for s in await uow.group_schedules.get_by_cabinet_in_date_range(data.date, data.date, data.cabinet_id):
                if s.id == group_schedule_id:
                    continue
                if _overlaps(data.start_time, data.end_time, s.start_time, s.end_time):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Аудиторія вже зайнята в цей час",
                    )

            for s in await uow.group_schedules.get_by_instructor_in_date_range(data.date, data.date, data.instructor_id):
                if s.id == group_schedule_id:
                    continue
                if _overlaps(data.start_time, data.end_time, s.start_time, s.end_time):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Інструктор вже має груповий розклад в цей час",
                    )

            for s in await uow.practice_schedules.get_by_instructor_in_date_range(data.date, data.date, data.instructor_id):
                if _overlaps(data.start_time, data.end_time, s.start_time, s.end_time):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Інструктор вже має практичний розклад в цей час",
                    )

            for s in await uow.group_schedules.get_by_group_in_date_range(data.date, data.date, schedule.group_id):
                if s.id == group_schedule_id:
                    continue
                if _overlaps(data.start_time, data.end_time, s.start_time, s.end_time):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Група вже має груповий розклад в цей час",
                    )

            return await uow.group_schedules.update(group_schedule_id, data)

    # --- Private helpers ---

    def _validate_slot_times(self, start_time: time, end_time: time, duration_delta: timedelta) -> None:
        if start_time >= end_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Час початку має бути раніше часу закінчення",
            )
        if start_time < settings.working_info.working_start_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Розклад не може починатися раніше {settings.working_info.working_start_time}",
            )
        if end_time > settings.working_info.working_end_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Розклад не може закінчуватися пізніше {settings.working_info.working_end_time}",
            )
        expected_end = _time_add(start_time, duration_delta)
        if expected_end != end_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Тривалість заняття не відповідає тривалості теоретичного заняття групи",
            )

    def _is_cabinet_free(
        self,
        cabinet_id: int,
        schedule_id: int | None,
        slot_date: date,
        start_time: time,
        end_time: time,
        existing_group: list,
        other_schedules: list,
    ) -> bool:
        for s in existing_group:
            if schedule_id is not None and s.id == schedule_id:
                continue
            if s.cabinet_id == cabinet_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        for s in other_schedules:
            if s.cabinet_id == cabinet_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        return True


    def _is_group_free(
        self,
        group_id: int,
        schedule_id: int | None,
        slot_date: date,
        start_time: time,
        end_time: time,
        existing_group: list,
        other_schedules: list,
    ) -> bool:
        for s in existing_group:
            if schedule_id is not None and s.id == schedule_id:
                continue
            if s.group_id == group_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        for s in other_schedules:
            if s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        return True


    def _is_instructor_free(
        self,
        instructor_id: int,
        schedule_id: int | None,
        slot_date: date,
        start_time: time,
        end_time: time,
        existing_group: list,
        existing_practice: list,
        other_schedules: list,
    ) -> bool:
        for s in existing_group:
            if schedule_id is not None and s.id == schedule_id:
                continue
            if s.instructor_id == instructor_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        for s in existing_practice:
            if s.instructor_id == instructor_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        for s in other_schedules:
            if s.instructor_id == instructor_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        return True
