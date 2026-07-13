"""Unit tests for VehicleService."""
import pytest
from fastapi import HTTPException

from services.vehicle_service import VehicleService
from core.schemas.vehicle import VehicleSchema, VehicleCreateSchema, VehicleUpdateSchema
from core.schemas.category_transmission import CategoryTransmissionSchema
from fakes.uow import FakeUnitOfWork
from datetime import time


def make_vehicle(id: int, plate: str, cat_id: int = 1, trans_id: int = 1, is_active: bool = True) -> VehicleSchema:
    return VehicleSchema(
        id=id, brand="Toyota", model="Corolla", manufacture_year=2020,
        license_plate=plate, category_id=cat_id, transmission_id=trans_id, is_active=is_active,
    )


def make_ct(cat_id: int = 1, trans_id: int = 1, is_active: bool = True) -> CategoryTransmissionSchema:
    return CategoryTransmissionSchema(
        category_id=cat_id, transmission_id=trans_id,
        practice_lessons_amount=10, practice_lesson_duration=time(1, 0),
        description="Test CT", is_active=is_active,
    )


async def test_get_all_vehicles_empty():
    uow = FakeUnitOfWork()
    service = VehicleService(uow=uow)
    result = await service.get_all_vehicles()
    assert result == []


async def test_get_all_vehicles_returns_list():
    uow = FakeUnitOfWork()
    uow.vehicles._store = [make_vehicle(1, "AA1111AA"), make_vehicle(2, "BB2222BB")]
    service = VehicleService(uow=uow)
    result = await service.get_all_vehicles()
    assert len(result) == 2


async def test_get_vehicle_by_id_found():
    uow = FakeUnitOfWork()
    uow.vehicles._store = [make_vehicle(1, "AA1111AA")]
    service = VehicleService(uow=uow)
    result = await service.get_vehicle_by_id(1)
    assert result.license_plate == "AA1111AA"


async def test_get_vehicle_by_id_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = VehicleService(uow=uow)
    with pytest.raises(HTTPException) as exc_info:
        await service.get_vehicle_by_id(999)
    assert exc_info.value.status_code == 404


async def test_get_vehicles_paginated():
    uow = FakeUnitOfWork()
    uow.vehicles._store = [make_vehicle(i, f"AA{i:04d}AA") for i in range(1, 6)]
    service = VehicleService(uow=uow)
    result = await service.get_vehicles_paginated(
        search=None, category_id=None, transmission_id=None,
        is_active=None, sort_by="id", sort_order="asc", page_size=3, page_number=1,
    )
    assert result.total_vehicles == 5
    assert len(result.vehicles) == 3


async def test_create_vehicle_success():
    uow = FakeUnitOfWork()
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    service = VehicleService(uow=uow)
    data = VehicleCreateSchema(
        brand="Honda", model="Civic", manufacture_year=2021,
        license_plate="CC3333CC", category_id=1, transmission_id=1,
    )
    result = await service.create_vehicle(data)
    assert result.license_plate == "CC3333CC"
    assert result.is_active is True


async def test_create_vehicle_ct_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = VehicleService(uow=uow)
    data = VehicleCreateSchema(
        brand="Honda", model="Civic", manufacture_year=2021,
        license_plate="CC3333CC", category_id=99, transmission_id=99,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.create_vehicle(data)
    assert exc_info.value.status_code == 404


async def test_create_vehicle_duplicate_plate_raises_409():
    uow = FakeUnitOfWork()
    uow.category_transmissions._category_transmissions = [make_ct(1, 1)]
    uow.vehicles._store = [make_vehicle(1, "CC3333CC")]
    service = VehicleService(uow=uow)
    data = VehicleCreateSchema(
        brand="Honda", model="Civic", manufacture_year=2021,
        license_plate="CC3333CC", category_id=1, transmission_id=1,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.create_vehicle(data)
    assert exc_info.value.status_code == 409


async def test_update_vehicle_success():
    uow = FakeUnitOfWork()
    uow.vehicles._store = [make_vehicle(1, "AA1111AA")]
    service = VehicleService(uow=uow)
    data = VehicleUpdateSchema(
        brand="BMW", model="X5", manufacture_year=2022,
        license_plate="DD4444DD", is_active=True,
    )
    result = await service.update_vehicle(1, data)
    assert result.brand == "BMW"
    assert result.license_plate == "DD4444DD"


async def test_update_vehicle_not_found_raises_404():
    uow = FakeUnitOfWork()
    service = VehicleService(uow=uow)
    data = VehicleUpdateSchema(
        brand="BMW", model="X5", manufacture_year=2022,
        license_plate="DD4444DD", is_active=True,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_vehicle(999, data)
    assert exc_info.value.status_code == 404


async def test_update_vehicle_plate_taken_raises_409():
    uow = FakeUnitOfWork()
    uow.vehicles._store = [
        make_vehicle(1, "AA1111AA"),
        make_vehicle(2, "BB2222BB"),
    ]
    service = VehicleService(uow=uow)
    # Rename vehicle 2's plate to AA1111AA (already taken by vehicle 1)
    data = VehicleUpdateSchema(
        brand="Toyota", model="Yaris", manufacture_year=2020,
        license_plate="AA1111AA", is_active=True,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.update_vehicle(2, data)
    assert exc_info.value.status_code == 409


async def test_update_vehicle_same_plate_does_not_raise():
    uow = FakeUnitOfWork()
    uow.vehicles._store = [make_vehicle(1, "AA1111AA")]
    service = VehicleService(uow=uow)
    data = VehicleUpdateSchema(
        brand="Updated", model="Model", manufacture_year=2023,
        license_plate="AA1111AA", is_active=False,
    )
    result = await service.update_vehicle(1, data)
    assert result.license_plate == "AA1111AA"
    assert result.is_active is False
