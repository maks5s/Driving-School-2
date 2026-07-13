from datetime import date, datetime, time, timedelta

from fastapi import Depends, HTTPException, status

from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.config import settings
from core.schemas.practice_schedule import (
    GeneratePracticeScheduleSchema,
    PracticeTimeSlotSchema,
    PracticeTimeSlotScheduleViewSchema,
    GetPracticeScheduleParametersSchema,
    FreePracticeScheduleParametersSchema,
    PracticeScheduleSchema,
    PracticeScheduleCreateSchema,
    PracticeScheduleUpdateSchema,
)
from core.schemas.user import UserReadSchema
from core.schemas.vehicle import VehicleSchema
from dependencies import get_uow
from schedule_generators.practice_schedule import (
    generate_practice_time_slots,
    generate_practice_schedule as _lp_generate,
)

_DUMMY_DATE = date(2000, 1, 1)


def _time_add(t: time, delta: timedelta) -> time | None:
    result_dt = datetime.combine(_DUMMY_DATE, t) + delta
    if result_dt.date() != _DUMMY_DATE:
        return None
    return result_dt.time()


def _overlaps(start1: time, end1: time, start2: time, end2: time) -> bool:
    return start1 < end2 and end1 > start2


class PracticeScheduleService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    async def generate_practice_schedule(
        self, data: GeneratePracticeScheduleSchema
    ) -> list[PracticeTimeSlotScheduleViewSchema]:
        async with self.uow as uow:
            today = date.today()
            if data.start_date <= today:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Невірна дата: початкова дата не має бути раніше завтрішнього дня ({today + timedelta(days=1)})",
                )
            if data.start_date > data.end_date:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Невірна дата: кінцева дата не має бути раніше початкової ({data.start_date})",
                )

            study_plan = await uow.students.get_plan_by_id(data.study_plan_id)
            if not study_plan:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Навчальний план не знайдено")

            existing_check = await uow.practice_schedules.get_all_by_student_and_category_transmission(
                study_plan.student_id, study_plan.category_id, study_plan.transmission_id
            )
            if existing_check:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Студент вже має практичний розклад для цього навчального плану",
                )

            practice_study = await uow.groups.get_practice_study_by_ids(
                study_plan.group_id, study_plan.transmission_id
            )
            if not practice_study:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Конфігурацію практичного навчання для цієї групи та типу трансмісії не знайдено",
                )

            active_vehicles = await uow.vehicles.get_all_active_by_category_transmission(
                study_plan.category_id,
                study_plan.transmission_id
            )
            if not active_vehicles:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Немає активних транспортних засобів для цієї категорії та типу трансмісії",
                )
            vehicle_ids = [v.id for v in active_vehicles]

            group_existing = await uow.group_schedules.get_by_instructor_in_date_range(
                data.start_date, data.end_date, data.instructor_id
            )
            practice_existing = await uow.practice_schedules.get_by_instructor_and_vehicles_in_date_range(
                data.start_date, data.end_date, data.instructor_id, vehicle_ids
            )

            try:
                time_slots = await generate_practice_time_slots(
                    start_date=data.start_date,
                    end_date=data.end_date,
                    working_start_time=settings.working_info.working_start_time,
                    working_end_time=settings.working_info.working_end_time,
                    schedule_duration=practice_study.practice_lesson_duration,
                    instructor_id=data.instructor_id,
                    vehicle_ids=vehicle_ids,
                    include_weekends=data.include_weekends,
                    group_existing=group_existing,
                    practice_existing=practice_existing,
                )
                selected_slots = _lp_generate(
                    time_slots=time_slots,
                    schedule_count=practice_study.practice_lessons_amount,
                    schedules_per_day=data.schedules_per_day,
                )
            except ValueError as e:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Не вдалося згенерувати розклад: спробуйте ширший діапазон дат або більше занять на день"
                )

            if len(selected_slots) != practice_study.practice_lessons_amount:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"Не вдалося згенерувати необхідну кількість занять: "
                        f"очікувалося {practice_study.practice_lessons_amount}, отримано {len(selected_slots)}"
                    ),
                )

            vehicles_map = {v.id: v for v in active_vehicles}
            instructor = await uow.users.get_by_id(data.instructor_id)
            instructor_view = UserReadSchema.model_validate(instructor)

            return [
                PracticeTimeSlotScheduleViewSchema(
                    date=slot.date,
                    start_time=slot.start_time,
                    end_time=slot.end_time,
                    vehicle=VehicleSchema.model_validate(vehicles_map[slot.vehicle_id]),
                    instructor=instructor_view,
                )
                for slot in selected_slots
            ]

    async def confirm_practice_schedule(
        self, study_plan_id: int, data: list[PracticeTimeSlotSchema]
    ) -> list[PracticeScheduleSchema]:
        async with self.uow as uow:
            study_plan = await uow.students.get_plan_by_id(study_plan_id)
            if not study_plan:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Навчальний план не знайдено")

            existing_check = await uow.practice_schedules.get_all_by_student_and_category_transmission(
                study_plan.student_id, study_plan.category_id, study_plan.transmission_id
            )
            if existing_check:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Студент вже має підтверджений практичний розклад для цього навчального плану",
                )

            practice_study = await uow.groups.get_practice_study_by_ids(
                study_plan.group_id, study_plan.transmission_id
            )

            if len(data) != practice_study.practice_lessons_amount:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Очікувалося {practice_study.practice_lessons_amount} занять, отримано {len(data)}",
                )

            duration_delta = timedelta(
                hours=practice_study.practice_lesson_duration.hour,
                minutes=practice_study.practice_lesson_duration.minute,
                seconds=practice_study.practice_lesson_duration.second,
            )

            vehs = await uow.vehicles.get_all_active_by_category_transmission(
                study_plan.category_id,
                study_plan.transmission_id
            )
            vehicles = {v.id for v in vehs}

            role = await uow.users.get_role_by_name(settings.roles.instructor)
            ins = await uow.users.get_all_active_by_role_id(role.id)
            instructors = {i.id for i in ins}

            start_date = None
            end_date = None

            for slot in data:
                self._validate_slot_times(slot.start_time, slot.end_time, duration_delta)

                if slot.vehicle_id not in vehicles:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=(
                            f"Транспортний засіб {slot.vehicle_id} не знайдено, не активний "
                            f"або не відповідає потрібній категорії/трансмісії"
                        ),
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

            slot_vehicle_ids = {s.vehicle_id for s in data}
            vehicle_existing_group_schedules = {}
            for v_id in slot_vehicle_ids:
                vehicle_existing_group_schedules[v_id] = await uow.practice_schedules.get_by_vehicle_in_date_range(
                    start_date, end_date, v_id
                )

            slot_instructor_ids = {s.instructor_id for s in data}
            instructor_existing_group_schedules = {}
            instructor_existing_practice_schedules = {}
            for i_id in slot_instructor_ids:
                instructor_existing_group_schedules[i_id] = await uow.group_schedules.get_by_instructor_in_date_range(
                    start_date, end_date, i_id
                )
                instructor_existing_practice_schedules[i_id] = await uow.practice_schedules.get_by_instructor_in_date_range(
                    start_date, end_date, i_id
                )

            for slot in data:
                for s in vehicle_existing_group_schedules[slot.vehicle_id]:
                    if s.date == slot.date and _overlaps(slot.start_time, slot.end_time, s.start_time, s.end_time):
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail=f"Vehicle {slot.vehicle_id} is already booked at {slot.date} {slot.start_time}",
                        )

                for s in instructor_existing_group_schedules[slot.instructor_id]:
                    if s.date == slot.date and _overlaps(slot.start_time, slot.end_time, s.start_time, s.end_time):
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail=(
                                f"Instructor {slot.instructor_id} already has a "
                                f"group schedule at {slot.date} {slot.start_time}"
                            ),
                        )

                for s in instructor_existing_practice_schedules[slot.instructor_id]:
                    if s.date == slot.date and _overlaps(slot.start_time, slot.end_time, s.start_time, s.end_time):
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail=(
                                f"Instructor {slot.instructor_id} already has a "
                                f"practice schedule at {slot.date} {slot.start_time}"
                            ),
                        )

            created = []
            for slot in data:
                created.append(
                    await uow.practice_schedules.create(
                        PracticeScheduleCreateSchema(
                            student_id=study_plan.student_id,
                            date=slot.date,
                            start_time=slot.start_time,
                            end_time=slot.end_time,
                            instructor_id=slot.instructor_id,
                            vehicle_id=slot.vehicle_id,
                        )
                    )
                )
            return created

    async def get_schedule_by_id(self, schedule_id: int) -> PracticeScheduleSchema:
        async with self.uow as uow:
            practice_schedule = await uow.practice_schedules.get_by_id(schedule_id)
            if not practice_schedule:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Практичний розклад не знайдено")

            return practice_schedule

    async def get_free_schedule_parameters(
        self, study_plan_id: int, data: GetPracticeScheduleParametersSchema, schedule_id: int | None = None
    ) -> FreePracticeScheduleParametersSchema:
        async with self.uow as uow:
            study_plan = await uow.students.get_plan_by_id(study_plan_id)
            if not study_plan:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Навчальний план не знайдено")

            practice_study = await uow.groups.get_practice_study_by_ids(
                study_plan.group_id, study_plan.transmission_id
            )

            if data.other_schedules is not None and len(data.other_schedules) != practice_study.practice_lessons_amount - 1:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"other_schedules має містити рівно {practice_study.practice_lessons_amount - 1} елементи",
                )

            duration_delta = timedelta(
                hours=practice_study.practice_lesson_duration.hour,
                minutes=practice_study.practice_lesson_duration.minute,
                seconds=practice_study.practice_lesson_duration.second,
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
                if data.instructor_id is not None:
                    is_free = self._is_instructor_free(
                        data.instructor_id, schedule_id, data.date, current, slot_end,
                        existing_group_on_date, existing_practice_on_date, other,
                    )
                if is_free and data.vehicle_id is not None:
                    is_free = self._is_vehicle_free(
                        data.vehicle_id, schedule_id, data.date, current, slot_end, existing_practice_on_date, other
                    )
                if is_free:
                    is_free = self._is_student_free(
                        study_plan.student_id, schedule_id, data.date, current, slot_end, existing_practice_on_date, other
                    )
                if is_free:
                    free_start_times.append(current)
                current = slot_end

            # --- Free vehicles (active + matching category/transmission) ---
            active_vehicles = await uow.vehicles.get_all_active_by_category_transmission(
                study_plan.category_id,
                study_plan.transmission_id
            )
            if data.start_time is not None:
                end_time = _time_add(data.start_time, duration_delta)
                if end_time is None:
                    end_time = settings.working_info.working_end_time
                active_vehicles = [
                    v for v in active_vehicles
                    if self._is_vehicle_free(
                        v.id, schedule_id, data.date, data.start_time, end_time, existing_practice_on_date, other
                    )
                ]

            # --- Free instructors (active + have group's category) ---
            role = await uow.users.get_role_by_name(settings.roles.instructor)
            eligible = await uow.users.get_all_active_by_role_id(role.id)

            category_eligible = []
            for instructor in eligible:
                qualifications = await uow.category_transmissions.get_instructor_qualifications(instructor.id)
                if any(q.category_id == study_plan.category_id
                       and q.transmission_id == study_plan.transmission_id for q in qualifications):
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

            return FreePracticeScheduleParametersSchema(
                start_times=free_start_times,
                vehicles=[VehicleSchema.model_validate(v) for v in active_vehicles],
                instructors=[UserReadSchema.model_validate(i) for i in category_eligible],
            )

    async def update_schedule(
        self, practice_schedule_id: int, data: PracticeScheduleUpdateSchema
    ) -> PracticeScheduleSchema:
        async with self.uow as uow:
            schedule = await uow.practice_schedules.get_by_id(practice_schedule_id)
            if not schedule:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Практичний розклад не знайдено"
                )

            tomorrow = date.today() + timedelta(days=1)
            if schedule.date != data.date and data.date < tomorrow:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Нова дата розкладу має бути не раніше завтрашнього дня",
                )

            vehicle = await uow.vehicles.get_by_id(schedule.vehicle_id)
            study_plan = await uow.students.get_plan_by_student_category_transmission(
                schedule.student_id,
                vehicle.category_id,
                vehicle.transmission_id
            )
            practice_study = await uow.groups.get_practice_study_by_ids(
                study_plan.group_id, study_plan.transmission_id
            )
            duration_delta = timedelta(
                hours=practice_study.practice_lesson_duration.hour,
                minutes=practice_study.practice_lesson_duration.minute,
                seconds=practice_study.practice_lesson_duration.second,
            )
            self._validate_slot_times(data.start_time, data.end_time, duration_delta)

            existing_vehicle = await uow.vehicles.get_by_id(schedule.vehicle_id)
            new_vehicle = await uow.vehicles.get_by_id(data.vehicle_id)
            if not new_vehicle:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Транспортний засіб не знайдено")
            if not new_vehicle.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Транспортний засіб не активний")
            if (
                new_vehicle.category_id != existing_vehicle.category_id
                or new_vehicle.transmission_id != existing_vehicle.transmission_id
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Транспортний засіб має належати до тих самих категорії та типу трансмісії, що й оригінальний",
                )

            instructor = await uow.users.get_by_id(data.instructor_id)
            if not instructor:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Інструктора не знайдено")
            if not instructor.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Інструктор не активний")

            for s in await uow.practice_schedules.get_by_vehicle_in_date_range(data.date, data.date, data.vehicle_id):
                if s.id == practice_schedule_id:
                    continue
                if _overlaps(data.start_time, data.end_time, s.start_time, s.end_time):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Транспортний засіб вже зайнятий в цей час",
                    )

            for s in await uow.group_schedules.get_by_instructor_in_date_range(data.date, data.date, data.instructor_id):
                if _overlaps(data.start_time, data.end_time, s.start_time, s.end_time):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Інструктор вже має груповий розклад в цей час",
                    )

            for s in await uow.practice_schedules.get_by_instructor_in_date_range(data.date, data.date, data.instructor_id):
                if s.id == practice_schedule_id:
                    continue
                if _overlaps(data.start_time, data.end_time, s.start_time, s.end_time):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Інструктор вже має практичний розклад в цей час",
                    )

            for s in await uow.practice_schedules.get_by_student_in_date_range(data.date, data.date, schedule.student_id):
                if s.id == practice_schedule_id:
                    continue
                if _overlaps(data.start_time, data.end_time, s.start_time, s.end_time):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Студент вже має практичний розклад в цей час",
                    )

            return await uow.practice_schedules.update(practice_schedule_id, data)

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
                detail="Тривалість заняття не відповідає необхідній тривалості практичного заняття",
            )

    def _is_vehicle_free(
        self,
        vehicle_id: int,
        schedule_id: int | None,
        slot_date: date,
        start_time: time,
        end_time: time,
        existing_practice: list,
        other_schedules: list,
    ) -> bool:
        for s in existing_practice:
            if schedule_id is not None and s.id == schedule_id:
                continue
            if s.vehicle_id == vehicle_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        for s in other_schedules:
            if s.vehicle_id == vehicle_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        return True


    def _is_student_free(
        self,
        student_id: int,
        schedule_id: int | None,
        slot_date: date,
        start_time: time,
        end_time: time,
        existing_practice: list,
        other_schedules: list,
    ) -> bool:
        for s in existing_practice:
            if schedule_id is not None and s.id == schedule_id:
                continue
            if s.student_id == student_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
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
            if s.instructor_id == instructor_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        for s in existing_practice:
            if schedule_id is not None and s.id == schedule_id:
                continue
            if s.instructor_id == instructor_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        for s in other_schedules:
            if s.instructor_id == instructor_id and s.date == slot_date and _overlaps(start_time, end_time, s.start_time, s.end_time):
                return False
        return True
