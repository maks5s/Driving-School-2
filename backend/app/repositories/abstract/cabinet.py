from abc import ABC, abstractmethod

from core.schemas.cabinet import CabinetSchema, CabinetCreateInternalSchema, CabinetUpdateSchema, CabinetPaginatedReadSchema


class AbstractCabinetRepository(ABC):
    @abstractmethod
    async def get_by_id(self, cabinet_id: int) -> CabinetSchema | None: ...

    @abstractmethod
    async def get_by_name(self, name: str) -> CabinetSchema | None: ...

    @abstractmethod
    async def get_all_active(self) -> list[CabinetSchema]: ...

    @abstractmethod
    async def get_all(self) -> list[CabinetSchema]: ...

    @abstractmethod
    async def create(self, data: CabinetCreateInternalSchema) -> CabinetSchema: ...

    @abstractmethod
    async def update(self, cabinet_id: int, data: CabinetUpdateSchema) -> CabinetSchema | None: ...

    @abstractmethod
    async def get_max_active_capacity(self) -> int | None: ...

    @abstractmethod
    async def get_cabinets_paginated(
        self,
        search: str | None,
        is_active: bool | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[CabinetPaginatedReadSchema], int]: ...
