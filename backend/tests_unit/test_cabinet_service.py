"""Unit tests for CabinetService."""
import pytest
from fastapi import HTTPException

from services.cabinet_service import CabinetService
from core.schemas.cabinet import CabinetSchema, CabinetCreateSchema, CabinetUpdateSchema
from fakes.uow import FakeUnitOfWork


def make_cabinet(id: int, name: str, is_active: bool = True, capacity: int = 30) -> CabinetSchema:
    return CabinetSchema(id=id, name=name, is_active=is_active, capacity=capacity)


async def test_get_all_cabinets_empty():
    uow = FakeUnitOfWork()
    service = CabinetService(uow=uow)
    result = await service.get_all_cabinets()
    assert result == []


async def test_get_all_cabinets_returns_all():
    uow = FakeUnitOfWork()
    uow.cabinets._store = [make_cabinet(1, "101"), make_cabinet(2, "202")]
    service = CabinetService(uow=uow)
    result = await service.get_all_cabinets()
    assert len(result) == 2
    assert result[0].name == "101"
    assert result[1].name == "202"


async def test_get_cabinets_paginated():
    uow = FakeUnitOfWork()
    uow.cabinets._store = [make_cabinet(i, f"Room{i}") for i in range(1, 6)]
    service = CabinetService(uow=uow)
    result = await service.get_cabinets_paginated(
        search=None, is_active=None, sort_order="asc", page_size=3, page_number=1
    )
    assert result.total_cabinets == 5
    assert len(result.cabinets) == 3


async def test_get_cabinets_paginated_filter_active():
    uow = FakeUnitOfWork()
    uow.cabinets._store = [
        make_cabinet(1, "101", is_active=True),
        make_cabinet(2, "202", is_active=False),
        make_cabinet(3, "303", is_active=True),
    ]
    service = CabinetService(uow=uow)
    result = await service.get_cabinets_paginated(
        search=None, is_active=True, sort_order="asc", page_size=10, page_number=1
    )
    assert result.total_cabinets == 2
    assert all(c.is_active for c in result.cabinets)


async def test_create_cabinet_success():
    uow = FakeUnitOfWork()
    service = CabinetService(uow=uow)
    data = CabinetCreateSchema(name="Room A", capacity=30)
    result = await service.create_cabinet(data)
    assert result.name == "Room A"
    assert result.is_active is True
    assert result.id is not None


async def test_create_cabinet_duplicate_name_raises_409():
    uow = FakeUnitOfWork()
    uow.cabinets._store = [make_cabinet(1, "Room A")]
    service = CabinetService(uow=uow)
    data = CabinetCreateSchema(name="Room A", capacity=30)
    with pytest.raises(HTTPException) as exc_info:
        await service.create_cabinet(data)
    assert exc_info.value.status_code == 409


async def test_update_cabinet_success():
    uow = FakeUnitOfWork()
    uow.cabinets._store = [make_cabinet(1, "Old Name")]
    service = CabinetService(uow=uow)
    data = CabinetUpdateSchema(name="New Name", capacity=30, is_active=True)
    result = await service.update_cabinet(1, data)
    assert result.name == "New Name"
    assert result.id == 1


async def test_update_cabinet_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = CabinetService(uow=uow)
    data = CabinetUpdateSchema(name="Any", capacity=30, is_active=True)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_cabinet(999, data)
    assert exc_info.value.status_code == 404


async def test_update_cabinet_duplicate_name_raises_409():
    uow = FakeUnitOfWork()
    uow.cabinets._store = [
        make_cabinet(1, "Room A"),
        make_cabinet(2, "Room B"),
    ]
    service = CabinetService(uow=uow)
    # Trying to rename cabinet 2 to "Room A" (already taken by cabinet 1)
    data = CabinetUpdateSchema(name="Room A", capacity=30, is_active=True)
    with pytest.raises(HTTPException) as exc_info:
        await service.update_cabinet(2, data)
    assert exc_info.value.status_code == 409


async def test_update_cabinet_same_name_does_not_raise():
    uow = FakeUnitOfWork()
    uow.cabinets._store = [make_cabinet(1, "Room A")]
    service = CabinetService(uow=uow)
    # Keeping the same name should NOT trigger duplicate check
    data = CabinetUpdateSchema(name="Room A", capacity=30, is_active=False)
    result = await service.update_cabinet(1, data)
    assert result.name == "Room A"
    assert result.is_active is False
