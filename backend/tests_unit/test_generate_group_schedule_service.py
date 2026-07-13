"""Unit tests for GroupScheduleService.generate_group_schedule."""
import pytest
from datetime import date, time, timedelta
from fastapi import HTTPException

from services.group_schedule_service import GroupScheduleService
from core.schemas.group import GroupSchema
from core.schemas.cabinet import CabinetSchema
from core.schemas.user import UserSchema
from core.schemas.group_schedule import GroupScheduleSchema, GenerateGroupScheduleSchema
from core.enums import GroupStudyStatus
from auth.utils import hash_password
from fakes.uow import FakeUnitOfWork


TODAY = date.today()
TOMORROW = TODAY + timedelta(days=1)
FUTURE_7 = TODAY + timedelta(days=7)
FUTURE_14 = TODAY + timedelta(days=14)
YESTERDAY = TODAY - timedelta(days=1)


def make_group(
    id: int = 1,
    lessons_amount: int = 1,
    duration: time = time(2, 0),
    instructor_id: int = 10,
    category_id: int = 1,
) -> GroupSchema:
    return GroupSchema(
        id=id, name=f"Group{id}", instructor_id=instructor_id, category_id=category_id,
        created_date=TODAY, study_status=GroupStudyStatus.CREATED,
        theory_lessons_amount=lessons_amount, theory_lesson_duration=duration,
        max_students=30,
    )


def make_cabinet(id: int, is_active: bool = True, capacity: int = 30) -> CabinetSchema:
    return CabinetSchema(id=id, name=f"Cab{id}", is_active=is_active, capacity=capacity)


def make_instructor(id: int, is_active: bool = True) -> UserSchema:
    return UserSchema(
        id=id, email=f"inst{id}@example.com", first_name="Ivan", last_name="Petrov",
        birthday=date(1985, 1, 1),
        hashed_password=hash_password("pass"),
        is_active=is_active, is_email_verified=True, role_id=3,
    )


def make_existing_group_schedule(
    id: int,
    group_id: int = 99,
    schedule_date: date = FUTURE_7,
    start: time = time(8, 0),
    end: time = time(10, 0),
    cabinet_id: int = 2,
    instructor_id: int = 10,
) -> GroupScheduleSchema:
    return GroupScheduleSchema(
        id=id, group_id=group_id, date=schedule_date,
        start_time=start, end_time=end,
        cabinet_id=cabinet_id, instructor_id=instructor_id,
    )


def make_generate_data(
    group_id: int = 1,
    start_date: date = TOMORROW,
    end_date: date = FUTURE_7,
    schedules_per_day: int = 2,
    include_weekends: bool = True,
) -> GenerateGroupScheduleSchema:
    return GenerateGroupScheduleSchema(
        group_id=group_id,
        start_date=start_date,
        end_date=end_date,
        schedules_per_day=schedules_per_day,
        include_weekends=include_weekends,
    )


def _base_uow(lessons: int = 1, duration: time = time(2, 0)) -> FakeUnitOfWork:
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=lessons, duration=duration, instructor_id=10)]
    uow.cabinets._store = [make_cabinet(1)]
    uow.users._users = [make_instructor(10)]
    return uow


# ---- Validation errors (before LP) ----

async def test_generate_group_schedule_start_date_today_raises_400():
    uow = _base_uow()
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(start_date=TODAY, end_date=FUTURE_7)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_group_schedule(data)
    assert exc_info.value.status_code == 400


async def test_generate_group_schedule_start_date_in_past_raises_400():
    uow = _base_uow()
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(start_date=YESTERDAY, end_date=FUTURE_7)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_group_schedule(data)
    assert exc_info.value.status_code == 400


async def test_generate_group_schedule_end_before_start_raises_400():
    uow = _base_uow()
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(start_date=FUTURE_7, end_date=TOMORROW)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_group_schedule(data)
    assert exc_info.value.status_code == 400


# ---- Resource-not-found errors ----

async def test_generate_group_schedule_group_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(group_id=999)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_group_schedule(data)
    assert exc_info.value.status_code == 404


async def test_generate_group_schedule_no_active_cabinets_raises_400():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1)]
    uow.cabinets._store = [make_cabinet(1, is_active=False)]
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(group_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_group_schedule(data)
    assert exc_info.value.status_code == 400


async def test_generate_group_schedule_no_cabinets_at_all_raises_400():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1)]
    # cabinets store is empty
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(group_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_group_schedule(data)
    assert exc_info.value.status_code == 400


# ---- Conflict errors ----

async def test_generate_group_schedule_already_has_schedule_raises_409():
    uow = _base_uow(lessons=1)
    uow.group_schedules._store = [
        make_existing_group_schedule(id=1, group_id=1)
    ]
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(group_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_group_schedule(data)
    assert exc_info.value.status_code == 409


# ---- LP / slot generation failures ----

async def test_generate_group_schedule_infeasible_too_few_days_raises_400():
    """Needs 3 lessons but date range is 1 day with schedules_per_day=1 — LP infeasible."""
    uow = _base_uow(lessons=3, duration=time(2, 0))
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(
        group_id=1,
        start_date=TOMORROW, end_date=TOMORROW,
        schedules_per_day=1,
        include_weekends=True,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_group_schedule(data)
    assert exc_info.value.status_code == 400


async def test_generate_group_schedule_instructor_fully_blocked_raises_400():
    """Instructor's entire day is covered by existing schedules — no free slots."""
    uow = _base_uow(lessons=1, duration=time(2, 0))
    # 6 back-to-back slots cover the full working day 08:00–20:00
    uow.group_schedules._store = [
        make_existing_group_schedule(
            id=i + 1,
            group_id=99,
            schedule_date=TOMORROW,
            start=time(8 + i * 2, 0),
            end=time(10 + i * 2, 0),
            cabinet_id=2,      # not an active cabinet, so only instructor is blocked
            instructor_id=10,
        )
        for i in range(6)
    ]
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(
        group_id=1,
        start_date=TOMORROW, end_date=TOMORROW,
        schedules_per_day=6,
        include_weekends=True,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_group_schedule(data)
    assert exc_info.value.status_code == 400


async def test_generate_group_schedule_cabinet_fully_blocked_raises_400():
    """Active cabinet is fully booked on the only available day."""
    uow = _base_uow(lessons=1, duration=time(2, 0))
    # Block cabinet 1 (the active one) for the entire day with schedules from a different instructor
    uow.group_schedules._store = [
        make_existing_group_schedule(
            id=i + 1,
            group_id=99,
            schedule_date=TOMORROW,
            start=time(8 + i * 2, 0),
            end=time(10 + i * 2, 0),
            cabinet_id=1,
            instructor_id=20,  # different instructor
        )
        for i in range(6)
    ]
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(
        group_id=1,
        start_date=TOMORROW, end_date=TOMORROW,
        schedules_per_day=6,
        include_weekends=True,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_group_schedule(data)
    assert exc_info.value.status_code == 400


# ---- Success scenarios ----

async def test_generate_group_schedule_success_slot_within_date_range():
    """Returned slot's date must be within the requested date range."""
    uow = _base_uow(lessons=1, duration=time(1, 0))
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(
        group_id=1,
        start_date=TOMORROW, end_date=FUTURE_7,
        schedules_per_day=2, include_weekends=True,
    )
    result = await service.generate_group_schedule(data)
    assert len(result) == 1
    assert TOMORROW <= result[0].date <= FUTURE_7


async def test_generate_group_schedule_success_multiple_lessons_spread_across_days():
    """3 lessons with schedules_per_day=1 must land on 3 distinct days."""
    uow = _base_uow(lessons=3, duration=time(2, 0))
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(
        group_id=1,
        start_date=TOMORROW, end_date=FUTURE_14,
        schedules_per_day=1, include_weekends=True,
    )
    result = await service.generate_group_schedule(data)
    assert len(result) == 3
    days_used = {slot.date for slot in result}
    assert len(days_used) == 3


async def test_generate_group_schedule_success_weekends_excluded():
    """All returned slots must be on weekdays when include_weekends=False."""
    uow = _base_uow(lessons=1, duration=time(2, 0))
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(
        group_id=1,
        start_date=TOMORROW, end_date=FUTURE_14,
        schedules_per_day=2, include_weekends=False,
    )
    result = await service.generate_group_schedule(data)
    assert len(result) == 1
    for slot in result:
        assert slot.date.weekday() < 5, f"Expected weekday, got {slot.date} ({slot.date.strftime('%A')})"


async def test_generate_group_schedule_success_two_cabinets():
    """With two active cabinets LP can assign lessons to either cabinet."""
    uow = _base_uow(lessons=2, duration=time(2, 0))
    uow.cabinets._store = [make_cabinet(1), make_cabinet(2)]
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(
        group_id=1,
        start_date=TOMORROW, end_date=FUTURE_7,
        schedules_per_day=2, include_weekends=True,
    )
    result = await service.generate_group_schedule(data)
    assert len(result) == 2
    for slot in result:
        assert slot.cabinet.id in (1, 2)


async def test_generate_group_schedule_success_partially_blocked_instructor():
    """Instructor blocked for part of the day still gets a slot in the free window."""
    uow = _base_uow(lessons=1, duration=time(2, 0))
    # Block instructor 08:00–16:00 (4 slots) — slots 16:00–18:00 and 18:00–20:00 remain
    uow.group_schedules._store = [
        make_existing_group_schedule(
            id=i + 1, group_id=99, schedule_date=TOMORROW,
            start=time(8 + i * 2, 0), end=time(10 + i * 2, 0),
            cabinet_id=2, instructor_id=10,
        )
        for i in range(4)  # 08-10, 10-12, 12-14, 14-16
    ]
    service = GroupScheduleService(uow=uow)
    data = make_generate_data(
        group_id=1,
        start_date=TOMORROW, end_date=TOMORROW,
        schedules_per_day=2, include_weekends=True,
    )
    result = await service.generate_group_schedule(data)
    assert len(result) == 1
    # Must be in the free window (16:00+)
    assert result[0].start_time >= time(16, 0)
