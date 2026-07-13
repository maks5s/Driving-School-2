"""Unit tests for GroupScheduleService (confirm and update logic)."""
import pytest
from datetime import date, time, timedelta
from fastapi import HTTPException

from services.group_schedule_service import GroupScheduleService
from core.schemas.group import GroupSchema
from core.schemas.cabinet import CabinetSchema
from core.schemas.user import UserSchema
from core.schemas.group_schedule import GroupTimeSlotSchema, GroupScheduleSchema, GroupScheduleUpdateSchema
from core.schemas.practice_schedule import PracticeScheduleSchema
from core.enums import GroupStudyStatus
from auth.utils import hash_password
from fakes.uow import FakeUnitOfWork


LESSON_DURATION = time(2, 0)
TOMORROW = date.today() + timedelta(days=1)
FUTURE = date.today() + timedelta(days=7)


def make_group(
    id: int = 1,
    lessons_amount: int = 1,
    duration: time = LESSON_DURATION,
    instructor_id: int = 10,
) -> GroupSchema:
    return GroupSchema(
        id=id, name=f"Group{id}", instructor_id=instructor_id, category_id=1,
        created_date=date.today(), study_status=GroupStudyStatus.CREATED,
        theory_lessons_amount=lessons_amount, theory_lesson_duration=duration,
        max_students=30,
    )


def make_cabinet(id: int, is_active: bool = True, capacity: int = 30) -> CabinetSchema:
    return CabinetSchema(id=id, name=f"Cab{id}", is_active=is_active, capacity=capacity)


def make_instructor(id: int, is_active: bool = True) -> UserSchema:
    return UserSchema(
        id=id, email=f"inst{id}@e.com", first_name="I", last_name="L",
        birthday=date.today() - timedelta(days=30 * 365),
        hashed_password=hash_password("pass"),
        is_active=is_active, is_email_verified=True, role_id=3,
    )


def make_slot(
    slot_date: date = FUTURE,
    start: time = time(8, 0),
    end: time = time(10, 0),
    cabinet_id: int = 1,
    instructor_id: int = 10,
) -> GroupTimeSlotSchema:
    return GroupTimeSlotSchema(
        date=slot_date, start_time=start, end_time=end,
        cabinet_id=cabinet_id, instructor_id=instructor_id,
    )


def make_existing_schedule(
    id: int = 1,
    group_id: int = 99,
    schedule_date: date = FUTURE,
    start: time = time(8, 0),
    end: time = time(10, 0),
    cabinet_id: int = 1,
    instructor_id: int = 10,
) -> GroupScheduleSchema:
    return GroupScheduleSchema(
        id=id, group_id=group_id, date=schedule_date,
        start_time=start, end_time=end,
        cabinet_id=cabinet_id, instructor_id=instructor_id,
    )


def make_practice_schedule(
    id: int = 100,
    instructor_id: int = 10,
    schedule_date: date = FUTURE,
    start: time = time(8, 0),
    end: time = time(10, 0),
) -> PracticeScheduleSchema:
    return PracticeScheduleSchema(
        id=id, student_id=1, instructor_id=instructor_id, vehicle_id=5,
        date=schedule_date, start_time=start, end_time=end,
    )


# ---- confirm_group_schedule ----

async def test_confirm_schedule_success():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, instructor_id=10)]
    uow.cabinets._store = [make_cabinet(1)]
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    slots = [make_slot(FUTURE, time(8, 0), time(10, 0), cabinet_id=1, instructor_id=10)]
    result = await service.confirm_group_schedule(1, slots)
    assert len(result) == 1
    assert result[0].group_id == 1
    assert result[0].cabinet_id == 1


async def test_confirm_schedule_group_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = GroupScheduleService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_group_schedule(999, [make_slot()])
    assert exc_info.value.status_code == 404


async def test_confirm_schedule_group_already_has_schedule_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1)]
    uow.group_schedules._store = [make_existing_schedule(id=1, group_id=1)]
    service = GroupScheduleService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_group_schedule(1, [make_slot()])
    assert exc_info.value.status_code == 409


async def test_confirm_schedule_wrong_lesson_count_raises_400():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=3)]
    uow.cabinets._store = [make_cabinet(1)]
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    # Submit 1 slot but group needs 3
    slots = [make_slot(FUTURE, time(8, 0), time(10, 0))]
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_group_schedule(1, slots)
    assert exc_info.value.status_code == 400


async def test_confirm_schedule_duration_mismatch_raises_400():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, duration=time(2, 0))]
    uow.cabinets._store = [make_cabinet(1)]
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    # Submit slot with wrong duration (1 hour instead of 2)
    slots = [make_slot(FUTURE, time(8, 0), time(9, 0))]
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_group_schedule(1, slots)
    assert exc_info.value.status_code == 400


async def test_confirm_schedule_cabinet_not_active_raises_404():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1)]
    uow.cabinets._store = [make_cabinet(1, is_active=False)]
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    slots = [make_slot(FUTURE, time(8, 0), time(10, 0), cabinet_id=1)]
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_group_schedule(1, slots)
    assert exc_info.value.status_code == 404


async def test_confirm_schedule_instructor_not_active_raises_404():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, instructor_id=10)]
    uow.cabinets._store = [make_cabinet(1)]
    uow.users._users = [make_instructor(10, is_active=False)]
    service = GroupScheduleService(uow=uow)
    slots = [make_slot(FUTURE, time(8, 0), time(10, 0), instructor_id=10)]
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_group_schedule(1, slots)
    assert exc_info.value.status_code == 404


async def test_confirm_schedule_submitted_slots_overlap_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=2)]
    uow.cabinets._store = [make_cabinet(1), make_cabinet(2)]
    uow.users._users = [make_instructor(10), make_instructor(11)]
    service = GroupScheduleService(uow=uow)
    # Two slots on same date, overlapping times (both 08:00–10:00)
    slots = [
        make_slot(FUTURE, time(8, 0), time(10, 0), cabinet_id=1, instructor_id=10),
        make_slot(FUTURE, time(9, 0), time(11, 0), cabinet_id=2, instructor_id=11),
    ]
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_group_schedule(1, slots)
    assert exc_info.value.status_code == 409


async def test_confirm_schedule_cabinet_conflict_with_existing_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, instructor_id=10)]
    uow.cabinets._store = [make_cabinet(1)]
    uow.users._users = [make_instructor(10)]
    # Existing schedule uses cabinet 1 on FUTURE at same time
    uow.group_schedules._store = [
        make_existing_schedule(id=5, group_id=99, schedule_date=FUTURE, start=time(8, 0), end=time(10, 0), cabinet_id=1, instructor_id=20)
    ]
    service = GroupScheduleService(uow=uow)
    slots = [make_slot(FUTURE, time(8, 0), time(10, 0), cabinet_id=1, instructor_id=10)]
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_group_schedule(1, slots)
    assert exc_info.value.status_code == 409


async def test_confirm_schedule_instructor_group_conflict_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, instructor_id=10)]
    uow.cabinets._store = [make_cabinet(1), make_cabinet(2)]
    uow.users._users = [make_instructor(10)]
    # Instructor 10 already has a group schedule on FUTURE at 08:00
    uow.group_schedules._store = [
        make_existing_schedule(id=5, group_id=99, schedule_date=FUTURE, start=time(8, 0), end=time(10, 0), cabinet_id=2, instructor_id=10)
    ]
    service = GroupScheduleService(uow=uow)
    slots = [make_slot(FUTURE, time(8, 0), time(10, 0), cabinet_id=1, instructor_id=10)]
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_group_schedule(1, slots)
    assert exc_info.value.status_code == 409


async def test_confirm_schedule_instructor_practice_conflict_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, instructor_id=10)]
    uow.cabinets._store = [make_cabinet(1)]
    uow.users._users = [make_instructor(10)]
    # Instructor 10 has a practice schedule at the same time
    uow.practice_schedules._store = [
        make_practice_schedule(id=200, instructor_id=10, schedule_date=FUTURE, start=time(8, 0), end=time(10, 0))
    ]
    service = GroupScheduleService(uow=uow)
    slots = [make_slot(FUTURE, time(8, 0), time(10, 0), cabinet_id=1, instructor_id=10)]
    with pytest.raises(HTTPException) as exc_info:
        await service.confirm_group_schedule(1, slots)
    assert exc_info.value.status_code == 409


# ---- update_schedule ----

async def test_update_schedule_success():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, duration=time(2, 0), instructor_id=10)]
    # Existing schedule on FUTURE date
    uow.group_schedules._store = [
        make_existing_schedule(id=1, group_id=1, schedule_date=FUTURE, start=time(8, 0), end=time(10, 0), cabinet_id=1, instructor_id=10)
    ]
    uow.cabinets._store = [make_cabinet(1)]
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    # Update: same date, different time slot
    data = GroupScheduleUpdateSchema(
        date=FUTURE, start_time=time(10, 0), end_time=time(12, 0),
        cabinet_id=1, instructor_id=10,
    )
    result = await service.update_schedule(1, data)
    assert result.start_time == time(10, 0)
    assert result.end_time == time(12, 0)


async def test_update_schedule_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = GroupScheduleService(uow=uow)
    data = GroupScheduleUpdateSchema(
        date=FUTURE, start_time=time(8, 0), end_time=time(10, 0),
        cabinet_id=1, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(999, data)
    assert exc_info.value.status_code == 404


async def test_update_schedule_new_date_too_early_raises_400():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, duration=time(2, 0))]
    uow.group_schedules._store = [
        make_existing_schedule(id=1, group_id=1, schedule_date=FUTURE)
    ]
    uow.cabinets._store = [make_cabinet(1)]
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    # New date is today (not at least tomorrow)
    data = GroupScheduleUpdateSchema(
        date=date.today(), start_time=time(8, 0), end_time=time(10, 0),
        cabinet_id=1, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 400


async def test_update_schedule_wrong_duration_raises_400():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, duration=time(2, 0))]
    uow.group_schedules._store = [
        make_existing_schedule(id=1, group_id=1, schedule_date=FUTURE, start=time(8, 0), end=time(10, 0))
    ]
    uow.cabinets._store = [make_cabinet(1)]
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    # end_time is 1 hour after start, but duration should be 2 hours
    data = GroupScheduleUpdateSchema(
        date=FUTURE, start_time=time(8, 0), end_time=time(9, 0),
        cabinet_id=1, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 400


async def test_update_schedule_cabinet_not_found_raises_404():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, duration=time(2, 0))]
    uow.group_schedules._store = [
        make_existing_schedule(id=1, group_id=1, schedule_date=FUTURE)
    ]
    # No cabinets
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    data = GroupScheduleUpdateSchema(
        date=FUTURE, start_time=time(8, 0), end_time=time(10, 0),
        cabinet_id=999, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 404


async def test_update_schedule_cabinet_inactive_raises_400():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, duration=time(2, 0))]
    uow.group_schedules._store = [
        make_existing_schedule(id=1, group_id=1, schedule_date=FUTURE)
    ]
    uow.cabinets._store = [make_cabinet(1, is_active=False)]
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    data = GroupScheduleUpdateSchema(
        date=FUTURE, start_time=time(8, 0), end_time=time(10, 0),
        cabinet_id=1, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 400


async def test_update_schedule_cabinet_conflict_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, lessons_amount=1, duration=time(2, 0))]
    uow.group_schedules._store = [
        # Schedule being updated (id=1)
        make_existing_schedule(id=1, group_id=1, schedule_date=FUTURE, start=time(8, 0), end=time(10, 0), cabinet_id=1),
        # Another schedule using same cabinet at the same new time slot (id=2)
        make_existing_schedule(id=2, group_id=99, schedule_date=FUTURE, start=time(10, 0), end=time(12, 0), cabinet_id=1, instructor_id=20),
    ]
    uow.cabinets._store = [make_cabinet(1)]
    uow.users._users = [make_instructor(10)]
    service = GroupScheduleService(uow=uow)
    # Move schedule 1 to 10:00–12:00 — conflicts with schedule 2 (same cabinet, same time)
    data = GroupScheduleUpdateSchema(
        date=FUTURE, start_time=time(10, 0), end_time=time(12, 0),
        cabinet_id=1, instructor_id=10,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_schedule(1, data)
    assert exc_info.value.status_code == 409
