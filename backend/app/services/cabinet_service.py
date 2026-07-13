from fastapi import Depends, HTTPException, status

from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.schemas.cabinet import CabinetSchema, CabinetCreateInternalSchema, CabinetUpdateSchema, CabinetCreateSchema, CabinetsPaginatedSchema
from dependencies import get_uow


class CabinetService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    async def get_all_cabinets(self) -> list[CabinetSchema]:
        async with self.uow as uow:
            return await uow.cabinets.get_all()

    async def get_cabinets_paginated(
        self,
        search: str | None,
        is_active: bool | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> CabinetsPaginatedSchema:
        async with self.uow as uow:
            cabinets, total = await uow.cabinets.get_cabinets_paginated(
                search=search,
                is_active=is_active,
                sort_order=sort_order,
                page_size=page_size,
                page_number=page_number,
            )
            return CabinetsPaginatedSchema(cabinets=cabinets, total_cabinets=total)

    async def create_cabinet(self, data: CabinetCreateSchema) -> CabinetSchema:
        async with self.uow as uow:
            existing = await uow.cabinets.get_by_name(data.name.lower())
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Аудиторія з такою назвою вже існує",
                )
            cabinet_data = CabinetCreateInternalSchema(
                name=data.name,
                capacity=data.capacity,
                is_active=True
            )
            return await uow.cabinets.create(cabinet_data)

    async def update_cabinet(self, cabinet_id: int, data: CabinetUpdateSchema) -> CabinetSchema:
        async with self.uow as uow:
            cabinet = await uow.cabinets.get_by_id(cabinet_id)
            if not cabinet:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Аудиторію не знайдено"
                )
            if data.name.lower() != cabinet.name.lower():
                existing = await uow.cabinets.get_by_name(data.name.lower())
                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Назва аудиторії вже зайнята",
                    )
            return await uow.cabinets.update(cabinet_id, data)
