"""Unit tests for PracticeScheduleService.generate_practice_schedule."""
import pytest
from datetime import date, time, timedelta
from fastapi import HTTPException

from services.practice_schedule_service import PracticeScheduleService
from core.schemas.user import UserSchema
from core.schemas.vehicle import VehicleSchema
from core.schemas.group_schedule import GroupScheduleSchema
from core.schemas.practice_schedule import PracticeScheduleSchema, GeneratePracticeScheduleSchema
from core.schemas.study_plan import StudyPlanSchema
from core.schemas.practice_group_study import PracticeGroupStudySchema
from auth.utils import hash_password
from fakes.uow import FakeUnitOfWork


TODAY = date.today()
TOMORROW = TODAY + timedelta(days=1)
FUTURE_7 = TODAY + timedelta(days=7)
FUTURE_14 = TODAY + timedelta(days=14)
YESTERDAY = TODAY - timedelta(days=1)


def make_user(id: int, role_id: int = 3, is_active: bool = True) -> UserSchema:
    return UserSchema(
        id=id, email=f"user{id}@example.com", first_name="Test", last_name="User",
        birthday=date(2000, 1, 1),
        hashed_password=hash_password("pass"),
        is_active=is_active, is_email_verified=True, role_id=role_id,
    )


def make_vehicle(
    id: int, category_id: int = 1, transmission_id: int = 1, is_active: bool = True
) -> VehicleSchema:
    return VehicleSchema(
        id=id, brand="Toyota", model="Corolla", manufacture_year=2020,
        license_plate=f"AA{id:04d}BB",
        category_id=category_id, transmission_id=transmission_id,
        is_active=is_active,
    )


def make_plan(
    id: int = 1,
    student_id: int = 1,
    group_id: int = 1,
    category_id: int = 1,
    transmission_id: int = 1,
) -> StudyPlanSchema:
    return StudyPlanSchema(
        id=id, student_id=student_id, category_id=category_id,
        transmission_id=transmission_id, group_id=group_id,
        passed_theory=False, passed_practice=False,
    )


def make_practice_study(
    group_id: int = 1,
    transmission_id: int = 1,
    lessons: int = 1,
    duration: time = time(1, 0),
) -> PracticeGroupStudySchema:
    return PracticeGroupStudySchema(
        group_id=group_id, transmission_id=transmission_id,
        practice_lessons_amount=lessons,
        practice_lesson_duration=duration,
    )


def make_generate_data(
    study_plan_id: int = 1,
    start_date: date = TOMORROW,
    end_date: date = FUTURE_7,
    schedules_per_day: int = 2,
    include_weekends: bool = True,
    instructor_id: int = 10,
) -> GeneratePracticeScheduleSchema:
    return GeneratePracticeScheduleSchema(
        study_plan_id=study_plan_id,
        start_date=start_date,
        end_date=end_date,
        schedules_per_day=schedules_per_day,
        include_weekends=include_weekends,
        instructor_id=instructor_id,
    )


def _base_uow(lessons: int = 1, duration: time = time(1, 0)) -> FakeUnitOfWork:
    uow = FakeUnitOfWork()
    uow.students._study_plans = [make_plan(1, student_id=1, group_id=1, category_id=1, transmission_id=1)]
    uow.groups._practice_studies = [make_practice_study(group_id=1, transmission_id=1, lessons=lessons, duration=duration)]
    uow.vehicles._store = [make_vehicle(5, category_id=1, transmission_id=1, is_active=True)]
    uow.users._users = [make_user(10, role_id=3, is_active=True)]
    return uow


# ---- Validation errors (before LP) ----

async def test_generate_practice_schedule_start_date_today_raises_400():
    uow = _base_uow()
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(start_date=TODAY, end_date=FUTURE_7)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_practice_schedule(data)
    assert exc_info.value.status_code == 400


async def test_generate_practice_schedule_start_date_in_past_raises_400():
    uow = _base_uow()
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(start_date=YESTERDAY, end_date=FUTURE_7)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_practice_schedule(data)
    assert exc_info.value.status_code == 400


async def test_generate_practice_schedule_end_before_start_raises_400():
    uow = _base_uow()
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(start_date=FUTURE_7, end_date=TOMORROW)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_practice_schedule(data)
    assert exc_info.value.status_code == 400


# ---- Resource-not-found errors ----

async def test_generate_practice_schedule_plan_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(study_plan_id=999)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_practice_schedule(data)
    assert exc_info.value.status_code == 404


async def test_generate_practice_schedule_no_practice_study_config_raises_404():
    """Study plan exists but no PracticeGroupStudy record for group+transmission."""
    uow = FakeUnitOfWork()
    uow.students._study_plans = [make_plan(1)]
    # _practice_studies intentionally left empty
    uow.vehicles._store = [make_vehicle(5)]
    uow.users._users = [make_user(10)]
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(study_plan_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_practice_schedule(data)
    assert exc_info.value.status_code == 404


async def test_generate_practice_schedule_no_active_vehicles_raises_400():
    uow = FakeUnitOfWork()
    uow.students._study_plans = [make_plan(1)]
    uow.groups._practice_studies = [make_practice_study()]
    uow.vehicles._store = [make_vehicle(5, is_active=False)]
    uow.users._users = [make_user(10)]
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(study_plan_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_practice_schedule(data)
    assert exc_info.value.status_code == 400


async def test_generate_practice_schedule_no_vehicles_at_all_raises_400():
    uow = FakeUnitOfWork()
    uow.students._study_plans = [make_plan(1)]
    uow.groups._practice_studies = [make_practice_study()]
    # vehicles store is empty
    uow.users._users = [make_user(10)]
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(study_plan_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_practice_schedule(data)
    assert exc_info.value.status_code == 400


# ---- Conflict errors ----

async def test_generate_practice_schedule_already_has_schedule_raises_409():
    """Student already has a practice schedule for this study plan."""
    uow = _base_uow(lessons=1)
    uow.practice_schedules._store = [
        PracticeScheduleSchema(
            id=1, student_id=1, instructor_id=10, vehicle_id=5,
            date=FUTURE_7, start_time=time(9, 0), end_time=time(10, 0),
        )
    ]
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(study_plan_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_practice_schedule(data)
    assert exc_info.value.status_code == 409


# ---- LP / slot generation failures ----

async def test_generate_practice_schedule_infeasible_too_few_days_raises_400():
    """Needs 3 lessons but only 1 day available with schedules_per_day=1 — LP infeasible."""
    uow = _base_uow(lessons=3, duration=time(1, 0))
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(
        study_plan_id=1,
        start_date=TOMORROW, end_date=TOMORROW,
        schedules_per_day=1, include_weekends=True,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_practice_schedule(data)
    assert exc_info.value.status_code == 400


async def test_generate_practice_schedule_instructor_fully_blocked_raises_400():
    """Instructor's entire day blocked by group schedules — no free slots available."""
    uow = _base_uow(lessons=1, duration=time(1, 0))
    # 12 back-to-back 1h slots cover the full working day 08:00–20:00
    uow.group_schedules._store = [
        GroupScheduleSchema(
            id=i + 1, group_id=99,
            date=TOMORROW,
            start_time=time(8 + i, 0), end_time=time(9 + i, 0),
            cabinet_id=1, instructor_id=10,
        )
        for i in range(12)
    ]
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(
        study_plan_id=1,
        start_date=TOMORROW, end_date=TOMORROW,
        schedules_per_day=12, include_weekends=True,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_practice_schedule(data)
    assert exc_info.value.status_code == 400


async def test_generate_practice_schedule_vehicle_fully_blocked_raises_400():
    """Vehicle booked for the entire working day on the only available date."""
    uow = _base_uow(lessons=1, duration=time(1, 0))
    # Block vehicle 5 for all 12 one-hour slots of the working day
    uow.practice_schedules._store = [
        PracticeScheduleSchema(
            id=i + 1, student_id=99, instructor_id=20, vehicle_id=5,
            date=TOMORROW, start_time=time(8 + i, 0), end_time=time(9 + i, 0),
        )
        for i in range(12)
    ]
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(
        study_plan_id=1,
        start_date=TOMORROW, end_date=TOMORROW,
        schedules_per_day=12, include_weekends=True,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.generate_practice_schedule(data)
    assert exc_info.value.status_code == 400


# ---- Success scenarios ----

async def test_generate_practice_schedule_success_slot_within_date_range():
    """Returned slot's date must fall within the requested range."""
    uow = _base_uow(lessons=1, duration=time(1, 0))
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(
        study_plan_id=1,
        start_date=TOMORROW, end_date=FUTURE_7,
        schedules_per_day=2, include_weekends=True,
    )
    result = await service.generate_practice_schedule(data)
    assert len(result) == 1
    assert TOMORROW <= result[0].date <= FUTURE_7


async def test_generate_practice_schedule_success_multiple_lessons_spread_across_days():
    """3 lessons with schedules_per_day=1 must land on 3 distinct days."""
    uow = _base_uow(lessons=3, duration=time(1, 0))
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(
        study_plan_id=1,
        start_date=TOMORROW, end_date=FUTURE_14,
        schedules_per_day=1, include_weekends=True,
    )
    result = await service.generate_practice_schedule(data)
    assert len(result) == 3
    days_used = {slot.date for slot in result}
    assert len(days_used) == 3


async def test_generate_practice_schedule_success_weekends_excluded():
    """All returned slots must be on weekdays when include_weekends=False."""
    uow = _base_uow(lessons=1, duration=time(1, 0))
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(
        study_plan_id=1,
        start_date=TOMORROW, end_date=FUTURE_14,
        schedules_per_day=2, include_weekends=False,
    )
    result = await service.generate_practice_schedule(data)
    assert len(result) == 1
    for slot in result:
        assert slot.date.weekday() < 5, f"Expected weekday, got {slot.date} ({slot.date.strftime('%A')})"


async def test_generate_practice_schedule_success_multiple_vehicles():
    """With two active vehicles LP can assign lessons to either vehicle."""
    uow = _base_uow(lessons=2, duration=time(1, 0))
    uow.vehicles._store = [
        make_vehicle(5, category_id=1, transmission_id=1),
        make_vehicle(6, category_id=1, transmission_id=1),
    ]
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(
        study_plan_id=1,
        start_date=TOMORROW, end_date=FUTURE_7,
        schedules_per_day=2, include_weekends=True,
    )
    result = await service.generate_practice_schedule(data)
    assert len(result) == 2
    for slot in result:
        assert slot.vehicle.id in (5, 6)


async def test_generate_practice_schedule_success_instructor_partially_blocked():
    """Instructor blocked for part of the day — lesson placed in free window."""
    uow = _base_uow(lessons=1, duration=time(1, 0))
    # Block instructor 08:00–16:00 (8 one-hour slots)
    uow.group_schedules._store = [
        GroupScheduleSchema(
            id=i + 1, group_id=99,
            date=TOMORROW,
            start_time=time(8 + i, 0), end_time=time(9 + i, 0),
            cabinet_id=1, instructor_id=10,
        )
        for i in range(8)
    ]
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(
        study_plan_id=1,
        start_date=TOMORROW, end_date=TOMORROW,
        schedules_per_day=4, include_weekends=True,
    )
    result = await service.generate_practice_schedule(data)
    assert len(result) == 1
    assert result[0].start_time >= time(16, 0)


async def test_generate_practice_schedule_success_vehicle_partially_blocked():
    """Vehicle partially booked — lesson placed in free time window."""
    uow = _base_uow(lessons=1, duration=time(1, 0))
    # Block vehicle 5 for 08:00–14:00 (6 one-hour slots)
    uow.practice_schedules._store = [
        PracticeScheduleSchema(
            id=i + 1, student_id=99, instructor_id=20, vehicle_id=5,
            date=TOMORROW, start_time=time(8 + i, 0), end_time=time(9 + i, 0),
        )
        for i in range(6)
    ]
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(
        study_plan_id=1,
        start_date=TOMORROW, end_date=TOMORROW,
        schedules_per_day=6, include_weekends=True,
    )
    result = await service.generate_practice_schedule(data)
    assert len(result) == 1
    assert result[0].start_time >= time(14, 0)


async def test_generate_practice_schedule_success_two_lessons_same_day():
    """With schedules_per_day=2, two lessons can land on the same day."""
    uow = _base_uow(lessons=2, duration=time(1, 0))
    service = PracticeScheduleService(uow=uow)
    data = make_generate_data(
        study_plan_id=1,
        start_date=TOMORROW, end_date=TOMORROW,
        schedules_per_day=2, include_weekends=True,
    )
    result = await service.generate_practice_schedule(data)
    assert len(result) == 2
    # Both lessons on the same day
    assert all(s.date == TOMORROW for s in result)
    # Non-overlapping times
    times = sorted(result, key=lambda s: s.start_time)
    assert times[0].end_time <= times[1].start_time
