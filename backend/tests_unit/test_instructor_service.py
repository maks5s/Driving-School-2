"""Unit tests for InstructorService."""
import pytest
from datetime import date, time, timedelta
from fastapi import HTTPException

from services.instructor_service import InstructorService
from core.schemas.user import UserSchema
from core.schemas.category import CategorySchema
from core.schemas.transmission import TransmissionSchema
from core.schemas.category_transmission import CategoryTransmissionSchema
from core.schemas.instructor_category_transmission import InstructorCategoryTransmissionSchema
from auth.utils import hash_password
from fakes.uow import FakeUnitOfWork


def make_user(id: int, email: str, role_id: int, birthday: date) -> UserSchema:
    return UserSchema(
        id=id, email=email, first_name="Test", last_name="User",
        birthday=birthday, hashed_password=hash_password("pass"),
        is_active=True, is_email_verified=True, role_id=role_id,
    )


def make_category(id: int = 1, name: str = "B", age_to_get: int = 18) -> CategorySchema:
    return CategorySchema(id=id, name=name, theory_lessons_amount=20, theory_lesson_duration=time(2, 0), age_to_get=age_to_get)


def make_transmission(id: int = 1, name: str = "Manual") -> TransmissionSchema:
    return TransmissionSchema(id=id, name=name)


def make_ct(cat_id: int = 1, trans_id: int = 1) -> CategoryTransmissionSchema:
    return CategoryTransmissionSchema(
        category_id=cat_id, transmission_id=trans_id,
        practice_lessons_amount=10, practice_lesson_duration=time(1, 0),
        description="desc", is_active=True,
    )


ADULT = date.today() - timedelta(days=30 * 365)
# TOO_YOUNG = date.today() - timedelta(days=17 * 365)  # below age_to_get=18
TOO_YOUNG = date(day=date.today().day, month=date.today().month, year=date.today().year - 18) + timedelta(days=1)

async def test_get_all_instructors_returns_verified():
    uow = FakeUnitOfWork()
    uow.users._users = [
        make_user(1, "i1@e.com", role_id=3, birthday=ADULT),   # instructor, verified
        make_user(2, "i2@e.com", role_id=3, birthday=ADULT),
    ]
    # Ensure is_email_verified=True by overriding (make_user already sets it to True)
    service = InstructorService(uow=uow)
    result = await service.get_all_instructors()
    assert len(result) == 2


async def test_get_instructor_details_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = InstructorService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.get_instructor_details(999)
    assert exc_info.value.status_code == 404


async def test_get_instructor_details_wrong_role_raises_404():
    uow = FakeUnitOfWork()
    # User exists but has student role (2), not instructor (3)
    uow.users._users = [make_user(1, "student@e.com", role_id=2, birthday=ADULT)]
    service = InstructorService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.get_instructor_details(1)
    assert exc_info.value.status_code == 404


async def test_add_qualification_success():
    uow = FakeUnitOfWork()
    uow.users._users = [make_user(1, "inst@e.com", role_id=3, birthday=ADULT)]
    uow.category_transmissions._categories = [make_category(1, age_to_get=18)]
    uow.category_transmissions._transmissions = [make_transmission(1)]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    service = InstructorService(uow=uow)
    result = await service.add_qualification(1, 1, 1)
    assert result.instructor_id == 1
    assert result.category_id == 1
    assert result.transmission_id == 1


async def test_add_qualification_instructor_not_found_raises_404():
    uow = FakeUnitOfWork()
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    service = InstructorService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.add_qualification(999, 1, 1)
    assert exc_info.value.status_code == 404


async def test_add_qualification_ct_not_found_raises_404():
    uow = FakeUnitOfWork()
    uow.users._users = [make_user(1, "inst@e.com", role_id=3, birthday=ADULT)]
    service = InstructorService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.add_qualification(1, 99, 99)
    assert exc_info.value.status_code == 404


async def test_add_qualification_instructor_too_young_raises_400():
    uow = FakeUnitOfWork()
    # age_to_get=18 but instructor is 17
    uow.users._users = [make_user(1, "young@e.com", role_id=3, birthday=TOO_YOUNG)]
    uow.category_transmissions._categories = [make_category(1, age_to_get=18)]
    uow.category_transmissions._transmissions = [make_transmission(1)]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    service = InstructorService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.add_qualification(1, 1, 1)
    assert exc_info.value.status_code == 400


async def test_add_qualification_already_exists_raises_409():
    uow = FakeUnitOfWork()
    uow.users._users = [make_user(1, "inst@e.com", role_id=3, birthday=ADULT)]
    uow.category_transmissions._categories = [make_category(1, age_to_get=18)]
    uow.category_transmissions._transmissions = [make_transmission(1)]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    # Pre-existing qualification
    uow.category_transmissions._instructor_qualifications = [
        InstructorCategoryTransmissionSchema(instructor_id=1, category_id=1, transmission_id=1)
    ]
    service = InstructorService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.add_qualification(1, 1, 1)
    assert exc_info.value.status_code == 409


async def test_remove_qualification_success():
    uow = FakeUnitOfWork()
    uow.category_transmissions._instructor_qualifications = [
        InstructorCategoryTransmissionSchema(instructor_id=1, category_id=1, transmission_id=1)
    ]
    service = InstructorService(uow=uow)
    await service.remove_qualification(1, 1, 1)
    assert uow.category_transmissions._instructor_qualifications == []


async def test_remove_qualification_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = InstructorService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.remove_qualification(1, 1, 1)
    assert exc_info.value.status_code == 404
