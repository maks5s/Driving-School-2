"""Unit tests for StudentService."""
import pytest
from datetime import date, time, timedelta
from fastapi import HTTPException, BackgroundTasks

from services.student_service import StudentService
from core.schemas.user import UserSchema
from core.schemas.category import CategorySchema
from core.schemas.transmission import TransmissionSchema
from core.schemas.category_transmission import CategoryTransmissionSchema
from core.schemas.group import GroupSchema
from core.schemas.study_request import StudyRequestSchema, StudyRequestCreateSchema, StudyRequestUpdateSchema
from core.schemas.study_plan import StudyPlanSchema, StudyPlanUpdateSchema
from core.schemas.practice_schedule import PracticeScheduleSchema
from core.enums import StudyRequestStatus, GroupStudyStatus
from auth.utils import hash_password
from fakes.uow import FakeUnitOfWork


ADULT = date.today() - timedelta(days=25 * 365)
# TOO_YOUNG = date.today() - timedelta(days=16 * 365)  # passes schema but _calculate_age returns 15
TOO_YOUNG = date(day=date.today().day, month=date.today().month, year=date.today().year - 16) + timedelta(days=1)
DURATION = time(1, 0)


def make_student(id: int, birthday: date = ADULT) -> UserSchema:
    return UserSchema(
        id=id, email=f"student{id}@example.com", first_name="Stu", last_name="Dent",
        birthday=birthday, hashed_password=hash_password("pass"),
        is_active=True, is_email_verified=True, role_id=2,
    )


def make_category(id: int = 1, age_to_get: int = 16) -> CategorySchema:
    return CategorySchema(id=id, name="B", theory_lessons_amount=20, theory_lesson_duration=time(2, 0), age_to_get=age_to_get)


def make_ct(cat_id: int = 1, trans_id: int = 1, is_active: bool = True) -> CategoryTransmissionSchema:
    return CategoryTransmissionSchema(
        category_id=cat_id, transmission_id=trans_id,
        practice_lessons_amount=10, practice_lesson_duration=DURATION,
        description="desc", is_active=is_active,
    )


def make_group(id: int, status: GroupStudyStatus = GroupStudyStatus.CREATED) -> GroupSchema:
    return GroupSchema(
        id=id, name=f"Group{id}", instructor_id=10, category_id=1,
        created_date=date.today(), study_status=status,
        theory_lessons_amount=20, theory_lesson_duration=time(2, 0),
        max_students=30,
    )


def make_request(id: int, student_id: int, status: StudyRequestStatus = StudyRequestStatus.PENDING) -> StudyRequestSchema:
    return StudyRequestSchema(id=id, student_id=student_id, category_id=1, transmission_id=1, request_status=status)


def make_plan(
    id: int,
    student_id: int,
    group_id: int = 1,
    passed_theory: bool = False,
    passed_practice: bool = False,
) -> StudyPlanSchema:
    return StudyPlanSchema(
        id=id, student_id=student_id, category_id=1, transmission_id=1,
        group_id=group_id, passed_theory=passed_theory, passed_practice=passed_practice,
    )


def make_practice_schedule(student_id: int, schedule_date: date) -> PracticeScheduleSchema:
    return PracticeScheduleSchema(
        id=1, student_id=student_id, instructor_id=10, vehicle_id=5,
        date=schedule_date, start_time=time(8, 0), end_time=time(9, 0),
    )


# --- Student listing ---

async def test_get_all_students():
    uow = FakeUnitOfWork()
    uow.users._users = [make_student(1), make_student(2)]
    service = StudentService(uow=uow)
    result = await service.get_all_students()
    assert len(result) == 2


# --- create_request ---

async def test_create_request_success():
    uow = FakeUnitOfWork()
    uow.users._users = [make_student(1)]
    uow.category_transmissions._categories = [make_category(1, age_to_get=16)]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1, is_active=True)]
    service = StudentService(uow=uow)
    data = StudyRequestCreateSchema(student_id=1, category_id=1, transmission_id=1)
    result = await service.create_request(data)
    assert result.student_id == 1
    assert result.request_status == StudyRequestStatus.PENDING


async def test_create_request_student_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = StudentService(uow=uow)
    data = StudyRequestCreateSchema(student_id=999, category_id=1, transmission_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_request(data)
    assert exc_info.value.status_code == 404


async def test_create_request_ct_not_found_raises_404():
    uow = FakeUnitOfWork()
    uow.users._users = [make_student(1)]
    uow.category_transmissions._categories = [make_category(1)]
    service = StudentService(uow=uow)
    data = StudyRequestCreateSchema(student_id=1, category_id=99, transmission_id=99)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_request(data)
    assert exc_info.value.status_code == 404


async def test_create_request_ct_inactive_raises_404():
    uow = FakeUnitOfWork()
    uow.users._users = [make_student(1)]
    uow.category_transmissions._categories = [make_category(1, age_to_get=16)]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1, is_active=False)]
    service = StudentService(uow=uow)
    data = StudyRequestCreateSchema(student_id=1, category_id=1, transmission_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_request(data)
    assert exc_info.value.status_code == 404


async def test_create_request_student_too_young_raises_400():
    uow = FakeUnitOfWork()
    uow.users._users = [make_student(1, birthday=TOO_YOUNG)]  # 15 years old
    uow.category_transmissions._categories = [make_category(1, age_to_get=16)]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1, is_active=True)]
    service = StudentService(uow=uow)
    data = StudyRequestCreateSchema(student_id=1, category_id=1, transmission_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_request(data)
    assert exc_info.value.status_code == 400


async def test_create_request_already_has_pending_raises_409():
    uow = FakeUnitOfWork()
    uow.users._users = [make_student(1)]
    uow.category_transmissions._categories = [make_category(1, age_to_get=16)]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    uow.students._study_requests = [make_request(1, student_id=1, status=StudyRequestStatus.PENDING)]
    service = StudentService(uow=uow)
    data = StudyRequestCreateSchema(student_id=1, category_id=1, transmission_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_request(data)
    assert exc_info.value.status_code == 409


async def test_create_request_already_accepted_same_ct_raises_409():
    uow = FakeUnitOfWork()
    uow.users._users = [make_student(1)]
    uow.category_transmissions._categories = [make_category(1, age_to_get=16)]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    uow.students._study_requests = [make_request(1, student_id=1, status=StudyRequestStatus.ACCEPTED)]
    service = StudentService(uow=uow)
    data = StudyRequestCreateSchema(student_id=1, category_id=1, transmission_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_request(data)
    assert exc_info.value.status_code == 409


async def test_create_request_currently_studying_raises_409():
    uow = FakeUnitOfWork()
    uow.users._users = [make_student(1)]
    uow.category_transmissions._categories = [make_category(1, age_to_get=16)]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    # Existing not-finished plan (passed_practice=False)
    uow.students._study_plans = [make_plan(1, student_id=1, passed_practice=False)]
    service = StudentService(uow=uow)
    data = StudyRequestCreateSchema(student_id=1, category_id=1, transmission_id=1)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_request(data)
    assert exc_info.value.status_code == 409


# --- update_plan ---

async def test_update_plan_mark_theory_passed_success():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, status=GroupStudyStatus.FINISHED)]
    uow.students._study_plans = [make_plan(1, student_id=1, group_id=1, passed_theory=False, passed_practice=False)]
    service = StudentService(uow=uow)
    data = StudyPlanUpdateSchema(passed_theory=True, passed_practice=False)
    result = await service.update_plan(1, data)
    assert result.passed_theory is True
    assert result.passed_practice is False


async def test_update_plan_mark_practice_passed_success():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, status=GroupStudyStatus.FINISHED)]
    uow.students._study_plans = [make_plan(1, student_id=1, group_id=1, passed_theory=True, passed_practice=False)]
    # Practice schedule with past date
    past_date = date.today() - timedelta(days=1)
    uow.practice_schedules._store = [make_practice_schedule(student_id=1, schedule_date=past_date)]
    service = StudentService(uow=uow)
    data = StudyPlanUpdateSchema(passed_theory=True, passed_practice=True)
    result = await service.update_plan(1, data)
    assert result.passed_practice is True


async def test_update_plan_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = StudentService(uow=uow)
    data = StudyPlanUpdateSchema(passed_theory=True, passed_practice=False)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_plan(999, data)
    assert exc_info.value.status_code == 404


async def test_update_plan_group_not_finished_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, status=GroupStudyStatus.STUDYING)]
    uow.students._study_plans = [make_plan(1, student_id=1, group_id=1)]
    service = StudentService(uow=uow)
    data = StudyPlanUpdateSchema(passed_theory=True, passed_practice=False)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_plan(1, data)
    assert exc_info.value.status_code == 409


async def test_update_plan_already_passed_practice_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, status=GroupStudyStatus.FINISHED)]
    uow.students._study_plans = [make_plan(1, student_id=1, passed_theory=True, passed_practice=True)]
    service = StudentService(uow=uow)
    data = StudyPlanUpdateSchema(passed_theory=True, passed_practice=True)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_plan(1, data)
    assert exc_info.value.status_code == 409


async def test_update_plan_theory_downgrade_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, status=GroupStudyStatus.FINISHED)]
    # Plan already has theory passed
    uow.students._study_plans = [make_plan(1, student_id=1, passed_theory=True, passed_practice=False)]
    service = StudentService(uow=uow)
    # Trying to mark theory as NOT passed (downgrade)
    data = StudyPlanUpdateSchema(passed_theory=False, passed_practice=False)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_plan(1, data)
    assert exc_info.value.status_code == 409


async def test_update_plan_practice_before_theory_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, status=GroupStudyStatus.FINISHED)]
    uow.students._study_plans = [make_plan(1, student_id=1, passed_theory=False, passed_practice=False)]
    service = StudentService(uow=uow)
    data = StudyPlanUpdateSchema(passed_theory=False, passed_practice=True)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_plan(1, data)
    assert exc_info.value.status_code == 409


async def test_update_plan_practice_not_done_no_schedule_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, status=GroupStudyStatus.FINISHED)]
    uow.students._study_plans = [make_plan(1, student_id=1, passed_theory=True, passed_practice=False)]
    # No practice schedule at all
    service = StudentService(uow=uow)
    data = StudyPlanUpdateSchema(passed_theory=True, passed_practice=True)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_plan(1, data)
    assert exc_info.value.status_code == 409


async def test_update_plan_practice_not_done_future_schedule_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, status=GroupStudyStatus.FINISHED)]
    uow.students._study_plans = [make_plan(1, student_id=1, passed_theory=True, passed_practice=False)]
    # Last practice schedule is in the future
    future_date = date.today() + timedelta(days=1)
    uow.practice_schedules._store = [make_practice_schedule(student_id=1, schedule_date=future_date)]
    service = StudentService(uow=uow)
    data = StudyPlanUpdateSchema(passed_theory=True, passed_practice=True)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_plan(1, data)
    assert exc_info.value.status_code == 409


# --- get_plan_by_student_category_transmission ---

async def test_get_plan_found():
    uow = FakeUnitOfWork()
    uow.students._study_plans = [make_plan(1, student_id=1)]
    service = StudentService(uow=uow)
    result = await service.get_plan_by_student_category_transmission(1, 1, 1)
    assert result.id == 1


async def test_get_plan_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = StudentService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.get_plan_by_student_category_transmission(99, 1, 1)
    assert exc_info.value.status_code == 404
