from sqlalchemy import select, func, or_
from sqlalchemy import asc as order_asc, desc as order_desc
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import Category, Transmission
from core.models.vehicle import Vehicle
from core.schemas.vehicle import VehicleSchema, VehicleCreateInternalSchema, VehicleUpdateSchema, VehiclePaginatedReadSchema
from repositories.abstract.vehicle import AbstractVehicleRepository


class SQLAlchemyVehicleRepository(AbstractVehicleRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, vehicle_id: int) -> VehicleSchema | None:
        vehicle = await self.session.get(Vehicle, vehicle_id)
        return VehicleSchema.model_validate(vehicle) if vehicle else None

    async def get_by_license_plate(self, license_plate: str) -> VehicleSchema | None:
        result = await self.session.execute(
            select(Vehicle).where(func.lower(Vehicle.license_plate) == license_plate.lower())
        )
        vehicle = result.scalar_one_or_none()
        return VehicleSchema.model_validate(vehicle) if vehicle else None

    async def get_all(self) -> list[VehicleSchema]:
        result = await self.session.execute(select(Vehicle))
        return [VehicleSchema.model_validate(v) for v in result.scalars().all()]

    async def create(self, data: VehicleCreateInternalSchema) -> VehicleSchema:
        vehicle = Vehicle(**data.model_dump())
        self.session.add(vehicle)
        await self.session.flush()
        await self.session.refresh(vehicle)
        return VehicleSchema.model_validate(vehicle)

    async def update(self, vehicle_id: int, data: VehicleUpdateSchema) -> VehicleSchema | None:
        vehicle = await self.session.get(Vehicle, vehicle_id)
        if not vehicle:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(vehicle, field, value)
        await self.session.flush()
        await self.session.refresh(vehicle)
        return VehicleSchema.model_validate(vehicle)

    async def get_all_active_by_category_transmission(
        self,
        category_id: int,
        transmission_id: int
    ) -> list[VehicleSchema]:
        result = await self.session.execute(
            select(Vehicle)
            .where(
                Vehicle.category_id == category_id,
                Vehicle.transmission_id == transmission_id,
                Vehicle.is_active == True,
            )
        )
        return [VehicleSchema.model_validate(u) for u in result.scalars().all()]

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
    ) -> tuple[list[VehiclePaginatedReadSchema], int]:
        stmt = (
            select(
                Vehicle.id,
                Vehicle.brand,
                Vehicle.model,
                Vehicle.manufacture_year,
                Vehicle.license_plate,
                Vehicle.category_id,
                Vehicle.transmission_id,
                Vehicle.is_active,
                func.concat(
                    Category.name,
                    " ",
                    Transmission.name
                ).label("category_transmission_name"),
            )
            .join(
                Category, Category.id == Vehicle.category_id,
            )
            .join(
                Transmission, Transmission.id == Vehicle.transmission_id,
            )
        )

        if search:
            like = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Vehicle.brand.ilike(like),
                    Vehicle.model.ilike(like),
                    Vehicle.license_plate.ilike(like),
                )
            )

        if is_active is not None:
            stmt = stmt.where(Vehicle.is_active == is_active)

        if category_id is not None:
            stmt = stmt.where(
                Vehicle.category_id == category_id,
                Vehicle.transmission_id == transmission_id,
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.session.execute(count_stmt)).scalar_one()

        sort_col_map = {
            "brand": Vehicle.brand,
            "model": Vehicle.model,
            "license_plate": Vehicle.license_plate,
        }
        sort_col = sort_col_map.get(sort_by, Vehicle.brand)
        stmt = stmt.order_by(order_desc(sort_col) if sort_order == "desc" else order_asc(sort_col))
        stmt = stmt.limit(page_size).offset((page_number - 1) * page_size)

        rows = (await self.session.execute(stmt)).mappings().all()
        vehicles = [
            VehiclePaginatedReadSchema(
                id=row["id"],
                brand=row["brand"],
                model=row["model"],
                manufacture_year=row["manufacture_year"],
                license_plate=row["license_plate"],
                category_id=row["category_id"],
                transmission_id=row["transmission_id"],
                is_active=row["is_active"],
                category_transmission_name=row["category_transmission_name"],
            )
            for row in rows
        ]
        return vehicles, total
