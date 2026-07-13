from abc import ABC, abstractmethod

from core.schemas.vehicle import VehicleSchema, VehicleCreateInternalSchema, VehicleUpdateSchema, VehiclePaginatedReadSchema


class AbstractVehicleRepository(ABC):
    @abstractmethod
    async def get_by_id(self, vehicle_id: int) -> VehicleSchema | None: ...

    @abstractmethod
    async def get_by_license_plate(self, license_plate: str) -> VehicleSchema | None: ...

    @abstractmethod
    async def get_all(self) -> list[VehicleSchema]: ...

    @abstractmethod
    async def create(self, data: VehicleCreateInternalSchema) -> VehicleSchema: ...

    @abstractmethod
    async def update(self, vehicle_id: int, data: VehicleUpdateSchema) -> VehicleSchema | None: ...

    @abstractmethod
    async def get_all_active_by_category_transmission(
            self,
            category_id: int,
            transmission_id: int
    ) -> list[VehicleSchema]: ...

    @abstractmethod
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
    ) -> tuple[list[VehiclePaginatedReadSchema], int]: ...
