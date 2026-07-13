"""Unit tests for CategoryTransmissionService."""
import pytest
from datetime import time
from fastapi import HTTPException

from services.category_transmission_service import CategoryTransmissionService
from core.schemas.category import CategorySchema, CategoryCreateSchema, CategoryUpdateSchema
from core.schemas.transmission import TransmissionSchema, TransmissionCreateSchema, TransmissionUpdateSchema
from core.schemas.category_transmission import (
    CategoryTransmissionSchema, CategoryTransmissionCreateSchema, CategoryTransmissionUpdateSchema,
)
from fakes.uow import FakeUnitOfWork


def make_category(id: int, name: str, age_to_get: int = 18) -> CategorySchema:
    return CategorySchema(
        id=id, name=name,
        theory_lessons_amount=20, theory_lesson_duration=time(2, 0), age_to_get=age_to_get,
    )


def make_transmission(id: int, name: str) -> TransmissionSchema:
    return TransmissionSchema(id=id, name=name)


def make_ct(cat_id: int, trans_id: int, is_active: bool = True) -> CategoryTransmissionSchema:
    return CategoryTransmissionSchema(
        category_id=cat_id, transmission_id=trans_id,
        practice_lessons_amount=10, practice_lesson_duration=time(1, 0),
        description="Test CT", is_active=is_active,
    )


# --- Category tests ---

async def test_create_category_success():
    uow = FakeUnitOfWork()
    service = CategoryTransmissionService(uow=uow)
    data = CategoryCreateSchema(name="B", theory_lessons_amount=30, theory_lesson_duration=time(2, 0), age_to_get=18)
    result = await service.create_category(data)
    assert result.name == "B"
    assert result.id is not None


async def test_create_category_duplicate_name_raises_409():
    uow = FakeUnitOfWork()
    uow.category_transmissions._categories = [make_category(1, "B")]
    service = CategoryTransmissionService(uow=uow)
    data = CategoryCreateSchema(name="B", theory_lessons_amount=20, theory_lesson_duration=time(2, 0), age_to_get=18)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_category(data)
    assert exc_info.value.status_code == 409


async def test_get_all_categories():
    uow = FakeUnitOfWork()
    uow.category_transmissions._categories = [make_category(1, "A"), make_category(2, "B")]
    service = CategoryTransmissionService(uow=uow)
    result = await service.get_all_categories()
    assert len(result) == 2


async def test_update_category_success():
    uow = FakeUnitOfWork()
    uow.category_transmissions._categories = [make_category(1, "A")]
    service = CategoryTransmissionService(uow=uow)
    data = CategoryUpdateSchema(name="A1", theory_lessons_amount=25, theory_lesson_duration=time(2, 0), age_to_get=18)
    result = await service.update_category(1, data)
    assert result.name == "A1"
    assert result.theory_lessons_amount == 25


async def test_update_category_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = CategoryTransmissionService(uow=uow)
    data = CategoryUpdateSchema(name="B", theory_lessons_amount=20, theory_lesson_duration=time(2, 0), age_to_get=18)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_category(999, data)
    assert exc_info.value.status_code == 404


async def test_update_category_name_taken_by_another_raises_409():
    uow = FakeUnitOfWork()
    uow.category_transmissions._categories = [make_category(1, "A"), make_category(2, "B")]
    service = CategoryTransmissionService(uow=uow)
    # Rename category 2 to "A" (taken by category 1)
    data = CategoryUpdateSchema(name="A", theory_lessons_amount=20, theory_lesson_duration=time(2, 0), age_to_get=18)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_category(2, data)
    assert exc_info.value.status_code == 409


async def test_update_category_same_name_does_not_raise():
    uow = FakeUnitOfWork()
    uow.category_transmissions._categories = [make_category(1, "A")]
    service = CategoryTransmissionService(uow=uow)
    data = CategoryUpdateSchema(name="A", theory_lessons_amount=15, theory_lesson_duration=time(2, 0), age_to_get=16)
    result = await service.update_category(1, data)
    assert result.name == "A"
    assert result.theory_lessons_amount == 15


# --- Transmission tests ---

async def test_create_transmission_success():
    uow = FakeUnitOfWork()
    service = CategoryTransmissionService(uow=uow)
    data = TransmissionCreateSchema(name="Manual")
    result = await service.create_transmission(data)
    assert result.name == "Manual"
    assert result.id is not None


async def test_create_transmission_duplicate_name_raises_409():
    uow = FakeUnitOfWork()
    uow.category_transmissions._transmissions = [make_transmission(1, "Manual")]
    service = CategoryTransmissionService(uow=uow)
    data = TransmissionCreateSchema(name="Manual")
    with pytest.raises(HTTPException) as exc_info:
        await service.create_transmission(data)
    assert exc_info.value.status_code == 409


async def test_update_transmission_success():
    uow = FakeUnitOfWork()
    uow.category_transmissions._transmissions = [make_transmission(1, "Manual")]
    service = CategoryTransmissionService(uow=uow)
    data = TransmissionUpdateSchema(name="Automatic")
    result = await service.update_transmission(1, data)
    assert result.name == "Automatic"


async def test_update_transmission_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = CategoryTransmissionService(uow=uow)
    data = TransmissionUpdateSchema(name="Auto")
    with pytest.raises(HTTPException) as exc_info:
        await service.update_transmission(999, data)
    assert exc_info.value.status_code == 404


async def test_update_transmission_name_taken_raises_409():
    uow = FakeUnitOfWork()
    uow.category_transmissions._transmissions = [
        make_transmission(1, "Manual"),
        make_transmission(2, "Automatic"),
    ]
    service = CategoryTransmissionService(uow=uow)
    data = TransmissionUpdateSchema(name="Manual")
    with pytest.raises(HTTPException) as exc_info:
        await service.update_transmission(2, data)
    assert exc_info.value.status_code == 409


async def test_get_all_transmissions():
    uow = FakeUnitOfWork()
    uow.category_transmissions._transmissions = [make_transmission(1, "Manual"), make_transmission(2, "Auto")]
    service = CategoryTransmissionService(uow=uow)
    result = await service.get_all_transmissions()
    assert len(result) == 2


# --- CategoryTransmission tests ---

async def test_create_ct_success():
    uow = FakeUnitOfWork()
    uow.category_transmissions._categories = [make_category(1, "B")]
    uow.category_transmissions._transmissions = [make_transmission(1, "Manual")]
    service = CategoryTransmissionService(uow=uow)
    data = CategoryTransmissionCreateSchema(
        category_id=1, transmission_id=1,
        practice_lessons_amount=10, practice_lesson_duration=time(1, 0),
        description="B Manual description",
    )
    result = await service.create_category_transmission(data)
    assert result.category_id == 1
    assert result.transmission_id == 1
    assert result.is_active is True


async def test_create_ct_category_not_found_raises_404():
    uow = FakeUnitOfWork()
    uow.category_transmissions._transmissions = [make_transmission(1, "Manual")]
    service = CategoryTransmissionService(uow=uow)
    data = CategoryTransmissionCreateSchema(
        category_id=99, transmission_id=1,
        practice_lessons_amount=10, practice_lesson_duration=time(1, 0),
        description="desc",
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.create_category_transmission(data)
    assert exc_info.value.status_code == 404


async def test_create_ct_transmission_not_found_raises_404():
    uow = FakeUnitOfWork()
    uow.category_transmissions._categories = [make_category(1, "B")]
    service = CategoryTransmissionService(uow=uow)
    data = CategoryTransmissionCreateSchema(
        category_id=1, transmission_id=99,
        practice_lessons_amount=10, practice_lesson_duration=time(1, 0),
        description="desc",
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.create_category_transmission(data)
    assert exc_info.value.status_code == 404


async def test_create_ct_already_exists_raises_409():
    uow = FakeUnitOfWork()
    uow.category_transmissions._categories = [make_category(1, "B")]
    uow.category_transmissions._transmissions = [make_transmission(1, "Manual")]
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    service = CategoryTransmissionService(uow=uow)
    data = CategoryTransmissionCreateSchema(
        category_id=1, transmission_id=1,
        practice_lessons_amount=5, practice_lesson_duration=time(1, 0),
        description="dup",
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.create_category_transmission(data)
    assert exc_info.value.status_code == 409


async def test_update_ct_success():
    uow = FakeUnitOfWork()
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    service = CategoryTransmissionService(uow=uow)
    data = CategoryTransmissionUpdateSchema(
        practice_lessons_amount=15, practice_lesson_duration=time(1, 30),
        description="Updated", is_active=False,
    )
    result = await service.update_category_transmission(1, 1, data)
    assert result.practice_lessons_amount == 15
    assert result.is_active is False


async def test_update_ct_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = CategoryTransmissionService(uow=uow)
    data = CategoryTransmissionUpdateSchema(
        practice_lessons_amount=15, practice_lesson_duration=time(1, 0),
        description="desc", is_active=True,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_category_transmission(99, 99, data)
    assert exc_info.value.status_code == 404


async def test_get_category_transmission_details_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = CategoryTransmissionService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.get_category_transmission_details(99, 99)
    assert exc_info.value.status_code == 404


async def test_get_all_category_transmissions():
    uow = FakeUnitOfWork()
    uow.category_transmissions._category_transmissions = [make_ct(1, 1), make_ct(1, 2)]
    service = CategoryTransmissionService(uow=uow)
    result = await service.get_all_category_transmissions()
    assert len(result) == 2


async def test_get_all_active_category_transmissions():
    uow = FakeUnitOfWork()
    uow.category_transmissions._category_transmissions = [
        make_ct(1, 1, is_active=True),
        make_ct(1, 2, is_active=False),
    ]
    service = CategoryTransmissionService(uow=uow)
    result = await service.get_all_active_category_transmissions()
    assert len(result) == 1
    assert result[0].transmission_id == 1
