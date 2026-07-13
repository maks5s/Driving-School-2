"""Unit tests for GroupService."""
import pytest
from datetime import date, time, timedelta
from fastapi import HTTPException

from services.group_service import GroupService
from core.schemas.group import GroupSchema, GroupCreateSchema, GroupUpdateSchema
from core.schemas.category import CategorySchema
from core.schemas.transmission import TransmissionSchema
from core.schemas.category_transmission import CategoryTransmissionSchema
from core.schemas.role import RoleSchema
from core.schemas.user import UserSchema
from core.enums import GroupStudyStatus
from auth.utils import hash_password
from fakes.uow import FakeUnitOfWork


BIRTHDAY = date.today() - timedelta(days=30 * 365)
DURATION = time(2, 0)


def make_instructor_user(id: int, role_id: int = 3) -> UserSchema:
    return UserSchema(
        id=id, email=f"inst{id}@example.com", first_name="Inst", last_name="User",
        birthday=BIRTHDAY, hashed_password=hash_password("pass"),
        is_active=True, is_email_verified=True, role_id=role_id,
    )


def make_category(id: int = 1) -> CategorySchema:
    return CategorySchema(id=id, name="B", theory_lessons_amount=20, theory_lesson_duration=DURATION, age_to_get=18)


def make_transmission(id: int, name: str = "Manual") -> TransmissionSchema:
    return TransmissionSchema(id=id, name=name)


def make_ct(cat_id: int = 1, trans_id: int = 1) -> CategoryTransmissionSchema:
    return CategoryTransmissionSchema(
        category_id=cat_id, transmission_id=trans_id,
        practice_lessons_amount=10, practice_lesson_duration=time(1, 0),
        description="desc", is_active=True,
    )


def make_group(id: int, name: str, status: GroupStudyStatus = GroupStudyStatus.CREATED, instructor_id: int = 1) -> GroupSchema:
    return GroupSchema(
        id=id, name=name, instructor_id=instructor_id, category_id=1,
        created_date=date.today(), study_status=status,
        theory_lessons_amount=20, theory_lesson_duration=DURATION,
        max_students=30,
    )


async def test_get_all_groups_empty():
    uow = FakeUnitOfWork()
    service = GroupService(uow=uow)
    result = await service.get_all_groups()
    assert result == []


async def test_get_all_groups_returns_list():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, "Group A"), make_group(2, "Group B")]
    service = GroupService(uow=uow)
    result = await service.get_all_groups()
    assert len(result) == 2


async def test_get_group_by_id_found():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, "Group A")]
    service = GroupService(uow=uow)
    result = await service.get_group_by_id(1)
    assert result.name == "Group A"


async def test_get_group_by_id_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = GroupService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.get_group_by_id(999)
    assert exc_info.value.status_code == 404


async def test_create_group_success():
    uow = FakeUnitOfWork()
    uow.users._users = [make_instructor_user(1)]
    uow.category_transmissions._categories = [make_category(1)]
    uow.category_transmissions._transmissions = [make_transmission(1)]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    from core.schemas.cabinet import CabinetSchema
    uow.cabinets._store = [CabinetSchema(id=1, name="101", capacity=30, is_active=True)]
    service = GroupService(uow=uow)
    data = GroupCreateSchema(name="Group Alpha", instructor_id=1, category_id=1, transmission_ids=[1], max_students=30)
    result = await service.create_group(data)
    assert result.name == "Group Alpha"
    assert result.study_status == GroupStudyStatus.CREATED
    # Practice studies created
    assert len(uow.groups._practice_studies) == 1
    assert uow.groups._practice_studies[0].transmission_id == 1


async def test_create_group_instructor_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = GroupService(uow=uow)
    data = GroupCreateSchema(name="Group X", instructor_id=999, category_id=1, transmission_ids=[1], max_students=30)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_group(data)
    assert exc_info.value.status_code == 404


async def test_create_group_user_is_not_instructor_raises_400():
    uow = FakeUnitOfWork()
    # Role id=2 is student, not instructor
    student_user = make_instructor_user(1, role_id=2)
    uow.users._users = [student_user]
    service = GroupService(uow=uow)
    data = GroupCreateSchema(name="Group X", instructor_id=1, category_id=1, transmission_ids=[1], max_students=30)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_group(data)
    assert exc_info.value.status_code == 400


async def test_create_group_category_not_found_raises_404():
    uow = FakeUnitOfWork()
    uow.users._users = [make_instructor_user(1)]
    service = GroupService(uow=uow)
    data = GroupCreateSchema(name="Group X", instructor_id=1, category_id=99, transmission_ids=[1], max_students=30)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_group(data)
    assert exc_info.value.status_code == 404


async def test_create_group_empty_transmission_list_raises_400():
    uow = FakeUnitOfWork()
    uow.users._users = [make_instructor_user(1)]
    uow.category_transmissions._categories = [make_category(1)]
    service = GroupService(uow=uow)
    # model_construct bypasses Pydantic schema validation so we can test the service-level check
    data = GroupCreateSchema.model_construct(name="Group X", instructor_id=1, category_id=1, transmission_ids=[])
    with pytest.raises(HTTPException) as exc_info:
        await service.create_group(data)
    assert exc_info.value.status_code == 400


async def test_create_group_invalid_transmission_raises_404():
    uow = FakeUnitOfWork()
    uow.users._users = [make_instructor_user(1)]
    uow.category_transmissions._categories = [make_category(1)]
    uow.category_transmissions._transmissions = [make_transmission(1)]
    service = GroupService(uow=uow)
    # transmission id=99 doesn't exist
    data = GroupCreateSchema(name="Group X", instructor_id=1, category_id=1, transmission_ids=[99], max_students=30)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_group(data)
    assert exc_info.value.status_code == 404


async def test_create_group_duplicate_name_raises_409():
    uow = FakeUnitOfWork()
    uow.users._users = [make_instructor_user(1)]
    uow.category_transmissions._categories = [make_category(1)]
    uow.category_transmissions._transmissions = [make_transmission(1)]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    uow.groups._groups = [make_group(1, "Group Alpha")]
    service = GroupService(uow=uow)
    data = GroupCreateSchema(name="Group Alpha", instructor_id=1, category_id=1, transmission_ids=[1], max_students=30)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_group(data)
    assert exc_info.value.status_code == 409


async def test_update_group_success_change_status_to_studying():
    # Status transitions from CREATED are now automatic (on schedule confirmation) — direct update raises 409
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, "Group A", status=GroupStudyStatus.CREATED, instructor_id=1)]
    uow.users._users = [make_instructor_user(1)]
    service = GroupService(uow=uow)
    data = GroupUpdateSchema(name="Group A", instructor_id=1, study_status=GroupStudyStatus.STUDYING)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_group(1, data)
    assert exc_info.value.status_code == 409


async def test_update_group_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = GroupService(uow=uow)
    data = GroupUpdateSchema(name="Any", instructor_id=1, study_status=GroupStudyStatus.STUDYING)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_group(999, data)
    assert exc_info.value.status_code == 404


async def test_update_group_already_finished_raises_409():
    # For a FINISHED group, trying to change the study_status raises 409
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, "Group A", status=GroupStudyStatus.FINISHED)]
    service = GroupService(uow=uow)
    data = GroupUpdateSchema(name="Group A", instructor_id=1)  # study_status defaults to STUDYING
    with pytest.raises(HTTPException) as exc_info:
        await service.update_group(1, data)
    assert exc_info.value.status_code == 409


async def test_update_group_status_back_to_created_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, "Group A", status=GroupStudyStatus.STUDYING, instructor_id=1)]
    uow.users._users = [make_instructor_user(1)]
    service = GroupService(uow=uow)
    data = GroupUpdateSchema(name="Group A", instructor_id=1, study_status=GroupStudyStatus.CREATED)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_group(1, data)
    assert exc_info.value.status_code == 409


async def test_update_group_created_to_finished_raises_409():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, "Group A", status=GroupStudyStatus.CREATED, instructor_id=1)]
    uow.users._users = [make_instructor_user(1)]
    service = GroupService(uow=uow)
    data = GroupUpdateSchema(name="Group A", instructor_id=1, study_status=GroupStudyStatus.FINISHED)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_group(1, data)
    assert exc_info.value.status_code == 409


async def test_update_group_change_instructor_to_nonexistent_raises_404():
    uow = FakeUnitOfWork()
    uow.groups._groups = [make_group(1, "Group A", instructor_id=1)]
    uow.users._users = [make_instructor_user(1)]
    service = GroupService(uow=uow)
    # Change instructor to non-existent user
    data = GroupUpdateSchema(name="Group A", instructor_id=999, study_status=GroupStudyStatus.STUDYING)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_group(1, data)
    assert exc_info.value.status_code == 404
