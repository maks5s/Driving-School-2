from sqlalchemy import select, func
from sqlalchemy import asc as order_asc, desc as order_desc
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.cabinet import Cabinet
from core.schemas.cabinet import CabinetSchema, CabinetCreateInternalSchema, CabinetUpdateSchema, CabinetPaginatedReadSchema
from repositories.abstract.cabinet import AbstractCabinetRepository


class SQLAlchemyCabinetRepository(AbstractCabinetRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, cabinet_id: int) -> CabinetSchema | None:
        cabinet = await self.session.get(Cabinet, cabinet_id)
        return CabinetSchema.model_validate(cabinet) if cabinet else None

    async def get_by_name(self, name: str) -> CabinetSchema | None:
        result = await self.session.execute(select(Cabinet).where(func.lower(Cabinet.name) == name.lower()))
        cabinet = result.scalar_one_or_none()
        return CabinetSchema.model_validate(cabinet) if cabinet else None

    async def get_max_active_capacity(self) -> int | None:
        result = await self.session.execute(
            select(func.max(Cabinet.capacity)).where(Cabinet.is_active == True)
        )
        return result.scalar_one_or_none()

    async def get_all_active(self) -> list[CabinetSchema]:
        result = await self.session.execute(
            select(Cabinet).where(Cabinet.is_active == True)
        )
        return [CabinetSchema.model_validate(c) for c in result.scalars().all()]

    async def get_all(self) -> list[CabinetSchema]:
        result = await self.session.execute(select(Cabinet))
        return [CabinetSchema.model_validate(c) for c in result.scalars().all()]

    async def create(self, data: CabinetCreateInternalSchema) -> CabinetSchema:
        cabinet = Cabinet(**data.model_dump())
        self.session.add(cabinet)
        await self.session.flush()
        await self.session.refresh(cabinet)
        return CabinetSchema.model_validate(cabinet)

    async def update(self, cabinet_id: int, data: CabinetUpdateSchema) -> CabinetSchema | None:
        cabinet = await self.session.get(Cabinet, cabinet_id)
        if not cabinet:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(cabinet, field, value)
        await self.session.flush()
        await self.session.refresh(cabinet)
        return CabinetSchema.model_validate(cabinet)

    async def get_cabinets_paginated(
        self,
        search: str | None,
        is_active: bool | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[CabinetPaginatedReadSchema], int]:
        stmt = select(Cabinet)

        if search:
            stmt = stmt.where(Cabinet.name.ilike(f"%{search}%"))

        if is_active is not None:
            stmt = stmt.where(Cabinet.is_active == is_active)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.session.execute(count_stmt)).scalar_one()

        stmt = stmt.order_by(order_desc(Cabinet.name) if sort_order == "desc" else order_asc(Cabinet.name))
        stmt = stmt.limit(page_size).offset((page_number - 1) * page_size)

        result = await self.session.execute(stmt)
        cabinets = [CabinetPaginatedReadSchema.model_validate(c) for c in result.scalars().all()]
        return cabinets, total
