"""Unit tests for PracticeScheduleService."""
import pytest
from datetime import date, time, timedelta
from fastapi import HTTPException

from services.practice_schedule_service import PracticeScheduleService
from core.schemas.user import UserSchema
from core.schemas.vehicle import VehicleSchema
from core.schemas.group_schedule import GroupScheduleSchema
from core.schemas.practice_schedule import (
    PracticeScheduleSchema,
    PracticeTimeSlotSchema,
    PracticeScheduleUpdateSchema,
)
from core.schemas.study_plan import StudyPlanSchema
from core.schemas.practice_group_study import PracticeGroupStudySchema
from auth.utils import hash_password
from fakes.uow import FakeUnitOfWork


ADULT = date(2000, 1, 1)
FUTURE_DATE = date.today() + timedelta(days=5)
TOMORROW = date.today() + timedelta(days=1)
YESTERDAY = date.today() - timedelta(days=1)


def make_user(id: int, role_id: int = 3, is_active: bool = True) -> UserSchema:
    return UserSchema(
        id=id, email=f"user{id}@example.com", first_name="Test", last_name="User",
        birthday=ADULT, hashed_password=hash_password("pass"),
        is_active=is_active, is_email_verified=True, role_id=role_id,
    )


def make_vehicle(id: int, category_id: int = 1, transmission_id: int = 1, is_active: bool = True) -> VehicleSchema:
    return VehicleSchema(
        id=id, brand="Toyota", model="Corolla", manufacture_year=2020,
        license_plate=f"AA{id:04d}BB", category_id=category_id,
        transmission_id=transmission_id, is_active=is_active,
    )


def make_plan(
    id: int,
    student_id: int,
    group_id: int = 1,
    category_id: int = 1,
    transmission_id: int = 1,
    passed_practice: bool = False,
) -> StudyPlanSchema:
    return StudyPlanSchema(
        id=id, student_id=student_id, category_id=category_id,
        transmission_id=transmission_id, group_id=group_id,
        passed_theory=False, passed_practice=passed_practice,
    )


def make_practice_study(
    group_id: int = 1,
    transmission_id: int = 1,
    lessons: int = 1,
    duration: time = time(1, 0),
) -> PracticeGroupStudySchema:
    return PracticeGroupStudySchema(
        group_id=group_id, transmission_id=transmission_id,
        practice_lessons_amount=lessons, practice_lesson_duration=duration,
    )


def make_practice_schedule(
    id: int,
    student_id: int = 1,
    vehicle_id: int = 5,
    instructor_id: int = 10,
    schedule_date: date = FUTURE_DATE,
    start_time: time = time(9, 0),
    end_time: time = time(10, 0),
) -> PracticeScheduleSchema:
    return PracticeScheduleSchema(
        id=id, student_id=student_id, vehicle_id=vehicle_id,
        instructor_id=instructor_id, date=schedule_date,
        start_time=start_time, end_time=end_time,
    )


def make_group_schedule(
    id: int,
    instructor_id: int = 10,
    group_id: int = 1,
    cabinet_id: int = 2,
    schedule_date: date = FUTURE_DATE,
    start_time: time = time(9, 0),
    end_time: time = time(10, 0),
) -> GroupScheduleSchema:
    return GroupScheduleSchema(
        id=id, group_id=group_id, instructor_id=instructor_id,
        cabinet_id=cabinet_id, date=schedule_date,
        start_time=start_time, end_time=end_time,
    )


def make_slot(
    vehicle_id: int = 5,
    instructor_id: int = 10,
    slot_date: date = FUTURE_DATE,
    start_time: time = time(9, 0),
    end_time: time = time(10, 0),
) -> PracticeTimeSlotSchema:
    return PracticeTimeSlotSchema(
        date=slot_date, start_time=start_time, end_time=end_time,
        vehicle_id=vehicle_id, instructor_id=instructor_id,
    )


def _base_uow_for_confirm(lessons: int = 1) -> FakeUnitOfWork:
    """UoW pre-configured for confirm_practice_schedule success."""
    uow = FakeUnitOfWork()
    uow.students._study_plans = [make_plan(1, student_id=1, group_id=1)]
    uow.groups._practice_studies = [make_practice_study(group_id=1, lessons=lessons)]
    uow.vehicles._store = [make_vehicle(5, category_id=1, transmission_id=1, is_active=True)]
    uow.users._users = [make_user(10, role_id=3, is_active=True)]
    return uow


def _base_uow_for_update() -> FakeUnitOfWork:
    """UoW pre-configured for update_schedule success path."""
    uow = FakeUnitOfWork()
    uow.practice_schedules._store = [make_practice_schedule(1)]
    uow.vehicles._store = [make_vehicle(5, category_id=1, transmission_id=1, is_active=True)]
    uow.students._study_plans = [make_plan(1, student_id=1, group_id=1)]
    uow.groups._practice_studies = [make_practice_study(group_id=1, lessons=1, duration=time(1, 0))]
    uow.users._users = [make_user(10, is_active=True)]
    return uow


# --- confirm_practice_schedule ---

async def test_confirm_practice_schedule_success():
    uow = _base_uow_for_confirm(lessons=1)
    service = PracticeScheduleService(uow=uow)
    result = await service.confirm_practice_schedule(1, [make_slot()])
    assert len(result) == 1
    assert result[0].student_id == 1
    assert result[0].vehicle_id == 5


async def test_confirm_practice_schedule_plan_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = PracticeScheduleService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_practice_schedule(999, [make_slot()])
    assert exc_info.value.status_code == 404


async def test_confirm_practice_schedule_already_has_schedule_raises_409():
    uow = _base_uow_for_confirm()
    # Pre-existing confirmed schedule for this student
    uow.practice_schedules._store = [make_practice_schedule(1, student_id=1)]
    service = PracticeScheduleService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_practice_schedule(1, [make_slot()])
    assert exc_info.value.status_code == 409


async def test_confirm_practice_schedule_wrong_lesson_count_raises_400():
    uow = _base_uow_for_confirm(lessons=2)
    service = PracticeScheduleService(uow=uow)
    # Submit only 1 slot but practice study requires 2
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_practice_schedule(1, [make_slot()])
    assert exc_info.value.status_code == 400


async def test_confirm_practice_schedule_vehicle_not_active_raises_404():
    uow = _base_uow_for_confirm()
    uow.vehicles._store = [make_vehicle(5, is_active=False)]
    service = PracticeScheduleService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_practice_schedule(1, [make_slot(vehicle_id=5)])
    assert exc_info.value.status_code == 404


async def test_confirm_practice_schedule_instructor_not_found_raises_404():
    uow = _base_uow_for_confirm()
    # No users — role lookup will return instructor role but get_all_active_by_role_id returns []
    uow.users._users = []
    service = PracticeScheduleService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_practice_schedule(1, [make_slot(instructor_id=10)])
    assert exc_info.value.status_code == 404


async def test_confirm_practice_schedule_submitted_slots_overlap_raises_409():
    uow = _base_uow_for_confirm(lessons=2)
    service = PracticeScheduleService(uow=uow)
    slot1 = make_slot(start_time=time(9, 0), end_time=time(10, 0))
    slot2 = make_slot(start_time=time(9, 30), end_time=time(10, 30))
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_practice_schedule(1, [slot1, slot2])
    assert exc_info.value.status_code == 409


async def test_confirm_practice_schedule_vehicle_conflict_raises_409():
    uow = _base_uow_for_confirm()
    # Existing practice schedule occupies the same vehicle at the same time
    uow.practice_schedules._store = [
        make_practice_schedule(99, student_id=2, vehicle_id=5, schedule_date=FUTURE_DATE,
                               start_time=time(9, 0), end_time=time(10, 0))
    ]
    service = PracticeScheduleService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_practice_schedule(1, [make_slot()])
    assert exc_info.value.status_code == 409


async def test_confirm_practice_schedule_instructor_group_conflict_raises_409():
    uow = _base_uow_for_confirm()
    uow.group_schedules._store = [
        make_group_schedule(99, instructor_id=10, schedule_date=FUTURE_DATE,
                            start_time=time(9, 0), end_time=time(10, 0))
    ]
    service = PracticeScheduleService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_practice_schedule(1, [make_slot(instructor_id=10)])
    assert exc_info.value.status_code == 409


async def test_confirm_practice_schedule_instructor_practice_conflict_raises_409():
    uow = _base_uow_for_confirm()
    uow.practice_schedules._store = [
        make_practice_schedule(99, student_id=2, instructor_id=10, vehicle_id=6,
                               schedule_date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0))
    ]
    service = PracticeScheduleService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_practice_schedule(1, [make_slot(instructor_id=10, vehicle_id=5)])
    assert exc_info.value.status_code == 409


# --- get_schedule_by_id ---

async def test_get_schedule_by_id_found():
    uow = FakeUnitOfWork()
    uow.practice_schedules._store = [make_practice_schedule(1)]
    service = PracticeScheduleService(uow=uow)
    result = await service.get_schedule_by_id(1)
    assert result.id == 1
    assert result.student_id == 1


async def test_get_schedule_by_id_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = PracticeScheduleService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.get_schedule_by_id(999)
    assert exc_info.value.status_code == 404


# --- update_schedule ---

async def test_update_schedule_success():
    uow = _base_uow_for_update()
    service = PracticeScheduleService(uow=uow)
    data = PracticeScheduleUpdateSchema(
        date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=5, instructor_id=10,
    )
    result = await service.update_schedule(1, data)
    assert result.date == FUTURE_DATE
    assert result.start_time == time(9, 0)


async def test_update_schedule_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = PracticeScheduleService(uow=uow)
    data = PracticeScheduleUpdateSchema(
        date=TOMORROW, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=5, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(999, data)
    assert exc_info.value.status_code == 404


async def test_update_schedule_date_too_early_raises_400():
    uow = _base_uow_for_update()
    service = PracticeScheduleService(uow=uow)
    # Existing schedule is on FUTURE_DATE; changing to YESTERDAY is invalid
    data = PracticeScheduleUpdateSchema(
        date=YESTERDAY, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=5, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 400


async def test_update_schedule_wrong_duration_raises_400():
    uow = _base_uow_for_update()
    service = PracticeScheduleService(uow=uow)
    # Duration should be 1 hour but end_time gives 2 hours
    data = PracticeScheduleUpdateSchema(
        date=FUTURE_DATE, start_time=time(9, 0), end_time=time(11, 0),
        vehicle_id=5, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 400


async def test_update_schedule_vehicle_not_found_raises_404():
    uow = _base_uow_for_update()
    service = PracticeScheduleService(uow=uow)
    data = PracticeScheduleUpdateSchema(
        date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=999, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 404


async def test_update_schedule_vehicle_not_active_raises_400():
    uow = _base_uow_for_update()
    uow.vehicles._store.append(make_vehicle(6, category_id=1, transmission_id=1, is_active=False))
    service = PracticeScheduleService(uow=uow)
    data = PracticeScheduleUpdateSchema(
        date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=6, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 400


async def test_update_schedule_vehicle_wrong_category_raises_400():
    uow = _base_uow_for_update()
    # Vehicle 6 has different category than original (vehicle 5 has category 1)
    uow.vehicles._store.append(make_vehicle(6, category_id=2, transmission_id=1, is_active=True))
    service = PracticeScheduleService(uow=uow)
    data = PracticeScheduleUpdateSchema(
        date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=6, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 400


async def test_update_schedule_instructor_not_found_raises_404():
    uow = _base_uow_for_update()
    service = PracticeScheduleService(uow=uow)
    data = PracticeScheduleUpdateSchema(
        date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=5, instructor_id=999,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 404


async def test_update_schedule_instructor_not_active_raises_400():
    uow = _base_uow_for_update()
    uow.users._users = [make_user(10, is_active=False)]
    service = PracticeScheduleService(uow=uow)
    data = PracticeScheduleUpdateSchema(
        date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=5, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 400


async def test_update_schedule_vehicle_conflict_raises_409():
    uow = _base_uow_for_update()
    # Another schedule uses the same vehicle on the same date with overlapping time
    uow.practice_schedules._store.append(
        make_practice_schedule(2, student_id=2, vehicle_id=5, schedule_date=FUTURE_DATE,
                               start_time=time(9, 0), end_time=time(10, 0))
    )
    service = PracticeScheduleService(uow=uow)
    data = PracticeScheduleUpdateSchema(
        date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=5, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 409


async def test_update_schedule_instructor_group_conflict_raises_409():
    uow = _base_uow_for_update()
    uow.group_schedules._store = [
        make_group_schedule(99, instructor_id=10, schedule_date=FUTURE_DATE,
                            start_time=time(9, 0), end_time=time(10, 0))
    ]
    service = PracticeScheduleService(uow=uow)
    data = PracticeScheduleUpdateSchema(
        date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=5, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 409


async def test_update_schedule_instructor_practice_conflict_raises_409():
    uow = _base_uow_for_update()
    # Second schedule has same instructor on same date overlapping time (different vehicle/student)
    uow.practice_schedules._store.append(
        make_practice_schedule(2, student_id=2, vehicle_id=6, instructor_id=10,
                               schedule_date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0))
    )
    # Need vehicle 6 to not interfere with vehicle conflict check (we're updating with vehicle_id=5)
    uow.vehicles._store.append(make_vehicle(6, category_id=1, transmission_id=1, is_active=True))
    service = PracticeScheduleService(uow=uow)
    data = PracticeScheduleUpdateSchema(
        date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=5, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 409


async def test_update_schedule_student_conflict_raises_409():
    uow = _base_uow_for_update()
    # Another schedule for same student, different vehicle/instructor, overlapping time
    uow.practice_schedules._store.append(
        make_practice_schedule(2, student_id=1, vehicle_id=6, instructor_id=11,
                               schedule_date=FUTURE_DATE, start_time=time(9, 30), end_time=time(10, 30))
    )
    uow.vehicles._store.append(make_vehicle(6, category_id=1, transmission_id=1, is_active=True))
    service = PracticeScheduleService(uow=uow)
    data = PracticeScheduleUpdateSchema(
        date=FUTURE_DATE, start_time=time(9, 0), end_time=time(10, 0),
        vehicle_id=5, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 409
