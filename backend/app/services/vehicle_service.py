from fastapi import Depends, HTTPException, status

from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.schemas.vehicle import VehicleSchema, VehicleCreateInternalSchema, VehicleUpdateSchema, VehicleCreateSchema, VehiclesPaginatedSchema
from dependencies import get_uow


class VehicleService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    async def get_all_vehicles(self) -> list[VehicleSchema]:
        async with self.uow as uow:
            return await uow.vehicles.get_all()

    async def get_vehicles_paginated(
        self,
        search: str | None,
        category_id: int | None,
        transmission_id: int | None,
        is_active: bool | None,
        sort_by: str,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> VehiclesPaginatedSchema:
        async with self.uow as uow:
            vehicles, total = await uow.vehicles.get_vehicles_paginated(
                search=search,
                category_id=category_id,
                transmission_id=transmission_id,
                is_active=is_active,
                sort_by=sort_by,
                sort_order=sort_order,
                page_size=page_size,
                page_number=page_number,
            )
            return VehiclesPaginatedSchema(vehicles=vehicles, total_vehicles=total)

    async def get_vehicle_by_id(self, vehicle_id: int) -> VehicleSchema:
        async with self.uow as uow:
            vehicle = await uow.vehicles.get_by_id(vehicle_id)
            if not vehicle:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Транспортний засіб не знайдено"
                )
            return vehicle

    async def create_vehicle(self, data: VehicleCreateSchema) -> VehicleSchema:
        async with self.uow as uow:
            ct = await uow.category_transmissions.get_by_ids(
                data.category_id, data.transmission_id
            )
            if not ct:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Комбінацію категорія-трансмісія не знайдено",
                )
            existing = await uow.vehicles.get_by_license_plate(data.license_plate.lower())
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Транспортний засіб з таким номерним знаком вже існує",
                )
            vehicle_data = VehicleCreateInternalSchema(
                brand=data.brand,
                model=data.model,
                manufacture_year=data.manufacture_year,
                license_plate=data.license_plate,
                category_id=data.category_id,
                transmission_id=data.transmission_id,
                is_active=True
            )
            return await uow.vehicles.create(vehicle_data)

    async def update_vehicle(
        self, vehicle_id: int, data: VehicleUpdateSchema
    ) -> VehicleSchema:
        async with self.uow as uow:
            vehicle = await uow.vehicles.get_by_id(vehicle_id)
            if not vehicle:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Транспортний засіб не знайдено"
                )
            if data.license_plate.lower() != vehicle.license_plate.lower():
                existing = await uow.vehicles.get_by_license_plate(data.license_plate.lower())
                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Номерний знак вже зайнятий",
                    )
            return await uow.vehicles.update(vehicle_id, data)
