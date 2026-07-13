from calendar import monthrange
from datetime import date, timedelta, time

from fastapi import Depends, HTTPException, status

from core.schemas.schedule import ScheduleGetSchema, GroupScheduleViewSchema, PracticeScheduleViewSchema
from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.enums import ScheduleViewType, ScheduleEntityType, ScheduleType, GroupStudyStatus
from dependencies import get_uow


def _get_last_month_day(first_day: date) -> date:
    _, last_day_num = monthrange(first_day.year, first_day.month)
    return date(year=first_day.year, month=first_day.month, day=last_day_num)


class GroupService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    async def get_schedule(
        self,
        data: ScheduleGetSchema,
    ) -> list[GroupScheduleViewSchema | PracticeScheduleViewSchema]:
        view_type = data.view_type
        start_date = data.start_date
        entity_type = data.entity_type
        entity_id = data.entity_id

        if view_type == ScheduleViewType.WEEK:
            if start_date.weekday() != 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Початкова дата має бути понеділком",
                )
            end_date = start_date + timedelta(days=6)
        else:
            if start_date.day != 1:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Початкова дата має бути першим днем місяця",
                )
            end_date = _get_last_month_day(start_date)

        if entity_type == ScheduleEntityType.STUDENT:
            return await self._get_student_schedule(entity_id, start_date, end_date)
        elif entity_type == ScheduleEntityType.INSTRUCTOR:
            return await self._get_instructor_schedule(entity_id, start_date, end_date)
        elif entity_type == ScheduleEntityType.GROUP:
            return await self._get_group_schedule(entity_id, start_date, end_date)
        elif entity_type == ScheduleEntityType.CABINET:
            return await self._get_cabinet_schedule(entity_id, start_date, end_date)
        elif entity_type == ScheduleEntityType.VEHICLE:
            return await self._get_vehicle_schedule(entity_id, start_date, end_date)

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Непідтримуваний тип сутності",
        )

    async def _get_student_schedule(
        self,
        student_id: int,
        start_date,
        end_date,
    ) -> list[GroupScheduleViewSchema | PracticeScheduleViewSchema]:
        async with self.uow as uow:
            student = await uow.users.get_by_id(student_id)
            if not student:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Студента не знайдено"
                )

            group_schedules = await uow.group_schedules.get_by_student_in_date_range(start_date, end_date, student_id)
            practice_schedules = await uow.practice_schedules.get_by_student_in_date_range(
                start_date, end_date, student_id
            )
            i_ids = set([g.instructor_id for g in group_schedules] + [p.instructor_id for p in practice_schedules])
            c_ids = set([g.cabinet_id for g in group_schedules])
            g_ids = set([g.group_id for g in group_schedules])
            v_ids = set([p.vehicle_id for p in practice_schedules])

            category_transmission_ids: set[tuple[int, int]] = set()
            instructors = {}
            cabinets = {}
            groups = {}
            vehicles = {}
            study_plans = {}

            for i in i_ids:
                instructors[i] = await uow.users.get_by_id(i)

            for i in c_ids:
                cabinets[i] = await uow.cabinets.get_by_id(i)

            for i in g_ids:
                groups[i] = await uow.groups.get_by_id(i)

            for i in v_ids:
                vehicles[i] = await uow.vehicles.get_by_id(i)
                category_transmission_ids.add((vehicles[i].category_id, vehicles[i].transmission_id))

            for cat_id, tr_id in category_transmission_ids:
                study_plans[(student.id, cat_id, tr_id)] = await uow.students.get_plan_by_student_category_transmission(
                    student.id,
                    cat_id,
                    tr_id
                )

            schedules = []
            for g in group_schedules:
                is_editable = False if groups[g.group_id].study_status == GroupStudyStatus.FINISHED else True

                schedules.append(
                    GroupScheduleViewSchema(
                        schedule_type=ScheduleType.GROUP,
                        id=g.id,
                        date=g.date,
                        start_time=g.start_time,
                        end_time=g.end_time,
                        instructor=instructors[g.instructor_id],
                        duration=time(g.end_time.hour - g.start_time.hour, g.end_time.minute - g.start_time.minute),
                        is_editable=is_editable,
                        cabinet=cabinets[g.cabinet_id],
                        group_name=groups[g.group_id].name
                    )
                )
            for p in practice_schedules:
                vehicle = vehicles[p.vehicle_id]
                is_editable = not study_plans[(student.id, vehicle.category_id, vehicle.transmission_id)].passed_practice

                schedules.append(
                    PracticeScheduleViewSchema(
                        schedule_type=ScheduleType.PRACTICE,
                        id=p.id,
                        date=p.date,
                        start_time=p.start_time,
                        end_time=p.end_time,
                        instructor=instructors[p.instructor_id],
                        duration=time(p.end_time.hour - p.start_time.hour, p.end_time.minute - p.start_time.minute),
                        is_editable=is_editable,
                        vehicle=vehicle,
                        student_initials=f"{student.last_name} {student.first_name[0]}."
                                         f"{f" {student.patronymic[0]}." if student.patronymic else ""}"
                    )
                )

            return schedules

    async def _get_instructor_schedule(
        self,
        instructor_id: int,
        start_date,
        end_date,
    ) -> list[GroupScheduleViewSchema | PracticeScheduleViewSchema]:
        async with self.uow as uow:
            instructor = await uow.users.get_by_id(instructor_id)
            if not instructor:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Інструктора не знайдено"
                )

            group_schedules = await uow.group_schedules.get_by_instructor_in_date_range(
                start_date, end_date, instructor_id
            )
            practice_schedules = await uow.practice_schedules.get_by_instructor_in_date_range(
                start_date, end_date, instructor_id
            )
            s_ids = set([p.student_id for p in practice_schedules])
            c_ids = set([g.cabinet_id for g in group_schedules])
            g_ids = set([g.group_id for g in group_schedules])
            v_ids = set([p.vehicle_id for p in practice_schedules])
            student_vehicle_ids = set([(p.student_id, p.vehicle_id) for p in practice_schedules])

            students = {}
            cabinets = {}
            groups = {}
            vehicles = {}
            study_plans = {}

            for i in s_ids:
                students[i] = await uow.users.get_by_id(i)

            for i in c_ids:
                cabinets[i] = await uow.cabinets.get_by_id(i)

            for i in g_ids:
                groups[i] = await uow.groups.get_by_id(i)

            for i in v_ids:
                vehicles[i] = await uow.vehicles.get_by_id(i)

            for st_id, veh_id in student_vehicle_ids:
                vehicle = vehicles[veh_id]

                plan_key = (st_id, vehicle.category_id, vehicle.transmission_id)

                if plan_key not in study_plans:
                    study_plans[plan_key] = (
                        await uow.students.get_plan_by_student_category_transmission(
                            st_id,
                            vehicle.category_id,
                            vehicle.transmission_id
                        )
                    )

            schedules = []
            for g in group_schedules:
                is_editable = False if groups[g.group_id].study_status == GroupStudyStatus.FINISHED else True

                schedules.append(
                    GroupScheduleViewSchema(
                        schedule_type=ScheduleType.GROUP,
                        id=g.id,
                        date=g.date,
                        start_time=g.start_time,
                        end_time=g.end_time,
                        instructor=instructor,
                        duration=time(g.end_time.hour - g.start_time.hour, g.end_time.minute - g.start_time.minute),
                        is_editable=is_editable,
                        cabinet=cabinets[g.cabinet_id],
                        group_name=groups[g.group_id].name
                    )
                )
            for p in practice_schedules:
                student = students[p.student_id]
                vehicle = vehicles[p.vehicle_id]
                is_editable = not study_plans[(student.id, vehicle.category_id, vehicle.transmission_id)].passed_practice

                schedules.append(
                    PracticeScheduleViewSchema(
                        schedule_type=ScheduleType.PRACTICE,
                        id=p.id,
                        date=p.date,
                        start_time=p.start_time,
                        end_time=p.end_time,
                        instructor=instructor,
                        duration=time(p.end_time.hour - p.start_time.hour, p.end_time.minute - p.start_time.minute),
                        is_editable=is_editable,
                        vehicle=vehicles[p.vehicle_id],
                        student_initials=f"{student.last_name} {student.first_name[0]}."
                                         f"{f" {student.patronymic[0]}." if student.patronymic else ""}"
                    )
                )

            return schedules

    async def _get_group_schedule(
        self,
        group_id: int,
        start_date,
        end_date,
    ) -> list[GroupScheduleViewSchema]:
        async with self.uow as uow:
            group = await uow.groups.get_by_id(group_id)
            if not group:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Групу не знайдено"
                )

            group_schedules = await uow.group_schedules.get_by_group_in_date_range(
                start_date, end_date, group_id
            )

            c_ids = set([g.cabinet_id for g in group_schedules])
            i_ids = set([g.instructor_id for g in group_schedules])

            cabinets = {}
            instructors = {}

            for i in c_ids:
                cabinets[i] = await uow.cabinets.get_by_id(i)

            for i in i_ids:
                instructors[i] = await uow.users.get_by_id(i)

            schedules = []
            for g in group_schedules:
                is_editable = False if group.study_status == GroupStudyStatus.FINISHED else True

                schedules.append(
                    GroupScheduleViewSchema(
                        schedule_type=ScheduleType.GROUP,
                        id=g.id,
                        date=g.date,
                        start_time=g.start_time,
                        end_time=g.end_time,
                        instructor=instructors[g.instructor_id],
                        duration=time(g.end_time.hour - g.start_time.hour, g.end_time.minute - g.start_time.minute),
                        is_editable=is_editable,
                        cabinet=cabinets[g.cabinet_id],
                        group_name=group.name
                    )
                )

            return schedules

    async def _get_cabinet_schedule(
        self,
        cabinet_id: int,
        start_date,
        end_date,
    ) -> list[GroupScheduleViewSchema]:
        async with self.uow as uow:
            cabinet = await uow.cabinets.get_by_id(cabinet_id)
            if not cabinet:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Аудиторію не знайдено"
                )

            group_schedules = await uow.group_schedules.get_by_cabinet_in_date_range(
                start_date, end_date, cabinet_id
            )

            g_ids = set([g.group_id for g in group_schedules])
            i_ids = set([g.instructor_id for g in group_schedules])

            groups = {}
            instructors = {}

            for i in g_ids:
                groups[i] = await uow.groups.get_by_id(i)

            for i in i_ids:
                instructors[i] = await uow.users.get_by_id(i)

            schedules = []
            for g in group_schedules:
                is_editable = False if groups[g.group_id].study_status == GroupStudyStatus.FINISHED else True

                schedules.append(
                    GroupScheduleViewSchema(
                        schedule_type=ScheduleType.GROUP,
                        id=g.id,
                        date=g.date,
                        start_time=g.start_time,
                        end_time=g.end_time,
                        instructor=instructors[g.instructor_id],
                        duration=time(g.end_time.hour - g.start_time.hour, g.end_time.minute - g.start_time.minute),
                        is_editable=is_editable,
                        cabinet=cabinet,
                        group_name=groups[g.group_id].name
                    )
                )

            return schedules

    async def _get_vehicle_schedule(
        self,
        vehicle_id: int,
        start_date,
        end_date,
    ) -> list[PracticeScheduleViewSchema]:
        async with self.uow as uow:
            vehicle = await uow.vehicles.get_by_id(vehicle_id)
            if not vehicle:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Транспортний засіб не знайдено"
                )

            practice_schedules = await uow.practice_schedules.get_by_vehicle_in_date_range(
                start_date, end_date, vehicle_id
            )
            s_ids = set([p.student_id for p in practice_schedules])
            i_ids = set([g.instructor_id for g in practice_schedules])

            students = {}
            instructors = {}
            study_plans = {}

            for i in s_ids:
                students[i] = await uow.users.get_by_id(i)
                study_plans[(i, vehicle.category_id, vehicle.transmission_id)] = (
                    await uow.students.get_plan_by_student_category_transmission(
                        i,
                        vehicle.category_id,
                        vehicle.transmission_id
                    )
                )

            for i in i_ids:
                instructors[i] = await uow.users.get_by_id(i)

            schedules = []
            for p in practice_schedules:
                student = students[p.student_id]
                is_editable = not study_plans[(student.id, vehicle.category_id, vehicle.transmission_id)].passed_practice

                schedules.append(
                    PracticeScheduleViewSchema(
                        schedule_type=ScheduleType.PRACTICE,
                        id=p.id,
                        date=p.date,
                        start_time=p.start_time,
                        end_time=p.end_time,
                        instructor=instructors[p.instructor_id],
                        duration=time(p.end_time.hour - p.start_time.hour, p.end_time.minute - p.start_time.minute),
                        is_editable=is_editable,
                        vehicle=vehicle,
                        student_initials=f"{student.last_name} {student.first_name[0]}."
                                         f"{f" {student.patronymic[0]}." if student.patronymic else ""}"
                    )
                )

            return schedules
