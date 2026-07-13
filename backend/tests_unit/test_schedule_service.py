"""Unit tests for ScheduleService (schedule_service.GroupService)."""
import pytest
from datetime import date, time, timedelta
from fastapi import HTTPException

from services.schedule_service import GroupService as ScheduleService
from core.schemas.user import UserSchema
from core.schemas.group import GroupSchema
from core.schemas.cabinet import CabinetSchema
from core.schemas.vehicle import VehicleSchema
from core.schemas.group_schedule import GroupScheduleSchema
from core.schemas.practice_schedule import PracticeScheduleSchema
from core.schemas.study_plan import StudyPlanSchema
from core.schemas.schedule import ScheduleGetSchema
from core.enums import ScheduleViewType, ScheduleEntityType, GroupStudyStatus
from auth.utils import hash_password
from fakes.uow import FakeUnitOfWork


ADULT = date(2000, 1, 1)

# Compute a Monday from the current week
_today = date.today()
THIS_MONDAY = _today - timedelta(days=_today.weekday())
THIS_TUESDAY = THIS_MONDAY + timedelta(days=1)
FIRST_OF_MONTH = date(_today.year, _today.month, 1)
MID_MONTH = FIRST_OF_MONTH + timedelta(days=14)

SCHEDULE_DATE = THIS_MONDAY  # within the week view


def make_user(id: int, role_id: int = 3) -> UserSchema:
    return UserSchema(
        id=id, email=f"user{id}@example.com", first_name="Test", last_name="User",
        birthday=ADULT, hashed_password=hash_password("pass"),
        is_active=True, is_email_verified=True, role_id=role_id,
    )


def make_group(id: int, status: GroupStudyStatus = GroupStudyStatus.STUDYING) -> GroupSchema:
    return GroupSchema(
        id=id, name=f"Group{id}", instructor_id=10, category_id=1,
        created_date=date(2025, 1, 1), study_status=status,
        theory_lessons_amount=20, theory_lesson_duration=time(2, 0),
        max_students=30,
    )


def make_cabinet(id: int) -> CabinetSchema:
    return CabinetSchema(id=id, name=f"Cabinet{id}", is_active=True, capacity=30)


def make_vehicle(id: int) -> VehicleSchema:
    return VehicleSchema(
        id=id, brand="Toyota", model="Corolla", manufacture_year=2020,
        license_plate=f"AA{id:04d}BB", category_id=1, transmission_id=1, is_active=True,
    )


def make_plan(id: int, student_id: int, category_id: int = 1, transmission_id: int = 1) -> StudyPlanSchema:
    return StudyPlanSchema(
        id=id, student_id=student_id, category_id=category_id,
        transmission_id=transmission_id, group_id=1,
        passed_theory=False, passed_practice=False,
    )


def make_practice_schedule(
    id: int,
    student_id: int = 1,
    instructor_id: int = 10,
    vehicle_id: int = 5,
    schedule_date: date = SCHEDULE_DATE,
) -> PracticeScheduleSchema:
    return PracticeScheduleSchema(
        id=id, student_id=student_id, instructor_id=instructor_id,
        vehicle_id=vehicle_id, date=schedule_date,
        start_time=time(9, 0), end_time=time(10, 0),
    )


def make_group_schedule(
    id: int,
    group_id: int = 1,
    instructor_id: int = 10,
    cabinet_id: int = 2,
    schedule_date: date = SCHEDULE_DATE,
) -> GroupScheduleSchema:
    return GroupScheduleSchema(
        id=id, group_id=group_id, instructor_id=instructor_id,
        cabinet_id=cabinet_id, date=schedule_date,
        start_time=time(9, 0), end_time=time(11, 0),
    )


# --- Date validation ---

async def test_get_schedule_week_view_non_monday_raises_400():
    uow = FakeUnitOfWork()
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_TUESDAY,
        entity_type=ScheduleEntityType.GROUP,
        entity_id=1,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.get_schedule(data)
    assert exc_info.value.status_code == 400


async def test_get_schedule_month_view_non_first_day_raises_400():
    uow = FakeUnitOfWork()
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.MONTH,
        start_date=MID_MONTH,
        entity_type=ScheduleEntityType.GROUP,
        entity_id=1,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.get_schedule(data)
    assert exc_info.value.status_code == 400



# --- Month view success ---

async def test_get_schedule_month_view_first_day_success():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1)]
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.MONTH,
        start_date=FIRST_OF_MONTH,
        entity_type=ScheduleEntityType.GROUP,
        entity_id=1,
    )
    result = await service.get_schedule(data)
    assert isinstance(result, list)


# --- Student schedule ---

async def test_get_student_schedule_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.STUDENT,
        entity_id=999,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.get_schedule(data)
    assert exc_info.value.status_code == 404


async def test_get_student_schedule_empty_returns_list():
    uow = FakeUnitOfWork()
    uow.users._users = [make_user(1, role_id=2)]
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.STUDENT,
        entity_id=1,
    )
    result = await service.get_schedule(data)
    assert result == []


async def test_get_student_schedule_with_practice_schedules():
    uow = FakeUnitOfWork()
    uow.users._users = [make_user(1, role_id=2), make_user(10, role_id=3)]
    uow.practice_schedules._store = [make_practice_schedule(1, student_id=1)]
    uow.vehicles._store = [make_vehicle(5)]
    uow.students._study_plans = [make_plan(1, student_id=1)]
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.STUDENT,
        entity_id=1,
    )
    result = await service.get_schedule(data)
    assert len(result) == 1


# --- Instructor schedule ---

async def test_get_instructor_schedule_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.INSTRUCTOR,
        entity_id=999,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.get_schedule(data)
    assert exc_info.value.status_code == 404


async def test_get_instructor_schedule_empty_returns_list():
    uow = FakeUnitOfWork()
    uow.users._users = [make_user(10, role_id=3)]
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.INSTRUCTOR,
        entity_id=10,
    )
    result = await service.get_schedule(data)
    assert result == []


async def test_get_instructor_schedule_with_practice_schedules():
    uow = FakeUnitOfWork()
    uow.users._users = [make_user(1, role_id=2), make_user(10, role_id=3)]
    uow.practice_schedules._store = [make_practice_schedule(1, student_id=1, instructor_id=10)]
    uow.vehicles._store = [make_vehicle(5)]
    uow.students._study_plans = [make_plan(1, student_id=1)]
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.INSTRUCTOR,
        entity_id=10,
    )
    result = await service.get_schedule(data)
    assert len(result) == 1


# --- Group schedule ---

async def test_get_group_schedule_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.GROUP,
        entity_id=999,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.get_schedule(data)
    assert exc_info.value.status_code == 404


async def test_get_group_schedule_empty_returns_list():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1)]
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.GROUP,
        entity_id=1,
    )
    result = await service.get_schedule(data)
    assert result == []


async def test_get_group_schedule_with_theory_lessons():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1)]
    uow.users._users = [make_user(10, role_id=3)]
    uow.cabinets._store = [make_cabinet(2)]
    uow.group_schedules._store = [make_group_schedule(1, group_id=1, instructor_id=10, cabinet_id=2)]
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.GROUP,
        entity_id=1,
    )
    result = await service.get_schedule(data)
    assert len(result) == 1
    assert result[0].group_name == "Group1"


# --- Cabinet schedule ---

async def test_get_cabinet_schedule_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.CABINET,
        entity_id=999,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.get_schedule(data)
    assert exc_info.value.status_code == 404


async def test_get_cabinet_schedule_empty_returns_list():
    uow = FakeUnitOfWork()
    uow.cabinets._store = [make_cabinet(2)]
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.CABINET,
        entity_id=2,
    )
    result = await service.get_schedule(data)
    assert result == []


async def test_get_cabinet_schedule_with_group_schedules():
    uow = FakeUnitOfWork()
    uow.cabinets._store = [make_cabinet(2)]
    uow.groups._groups = [make_group(1)]
    uow.users._users = [make_user(10, role_id=3)]
    uow.group_schedules._store = [make_group_schedule(1, group_id=1, cabinet_id=2, instructor_id=10)]
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.CABINET,
        entity_id=2,
    )
    result = await service.get_schedule(data)
    assert len(result) == 1


# --- Vehicle schedule ---

async def test_get_vehicle_schedule_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.VEHICLE,
        entity_id=999,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.get_schedule(data)
    assert exc_info.value.status_code == 404


async def test_get_vehicle_schedule_empty_returns_list():
    uow = FakeUnitOfWork()
    uow.vehicles._store = [make_vehicle(5)]
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.VEHICLE,
        entity_id=5,
    )
    result = await service.get_schedule(data)
    assert result == []


async def test_get_vehicle_schedule_with_practice_schedules():
    uow = FakeUnitOfWork()
    uow.vehicles._store = [make_vehicle(5)]
    uow.users._users = [make_user(1, role_id=2), make_user(10, role_id=3)]
    uow.practice_schedules._store = [make_practice_schedule(1, student_id=1, vehicle_id=5)]
    uow.students._study_plans = [make_plan(1, student_id=1)]
    service = ScheduleService(uow=uow)
    data = ScheduleGetSchema(
        view_type=ScheduleViewType.WEEK,
        start_date=THIS_MONDAY,
        entity_type=ScheduleEntityType.VEHICLE,
        entity_id=5,
    )
    result = await service.get_schedule(data)
    assert len(result) == 1
