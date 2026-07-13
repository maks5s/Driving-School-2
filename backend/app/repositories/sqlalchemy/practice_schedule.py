from datetime import date as dt
from sqlalchemy import or_, select, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import Vehicle
from core.models.practice_schedule import PracticeSchedule
from core.schemas.practice_schedule import (
    PracticeScheduleSchema,
    PracticeScheduleCreateSchema,
    PracticeScheduleUpdateSchema,
)
from repositories.abstract.practice_schedule import AbstractPracticeScheduleRepository


class SQLAlchemyPracticeScheduleRepository(AbstractPracticeScheduleRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, schedule_id: int) -> PracticeScheduleSchema | None:
        ps = await self.session.get(PracticeSchedule, schedule_id)
        return PracticeScheduleSchema.model_validate(ps) if ps else None

    async def get_all_by_student(self, student_id: int) -> list[PracticeScheduleSchema]:
        result = await self.session.execute(
            select(PracticeSchedule).where(PracticeSchedule.student_id == student_id)
        )
        return [PracticeScheduleSchema.model_validate(p) for p in result.scalars().all()]

    async def get_all_by_instructor(self, instructor_id: int) -> list[PracticeScheduleSchema]:
        result = await self.session.execute(
            select(PracticeSchedule).where(PracticeSchedule.instructor_id == instructor_id)
        )
        return [PracticeScheduleSchema.model_validate(p) for p in result.scalars().all()]

    async def get_all_by_vehicle(self, vehicle_id: int) -> list[PracticeScheduleSchema]:
        result = await self.session.execute(
            select(PracticeSchedule).where(PracticeSchedule.vehicle_id == vehicle_id)
        )
        return [PracticeScheduleSchema.model_validate(p) for p in result.scalars().all()]

    async def get_all_by_date(self, date: dt) -> list[PracticeScheduleSchema]:
        result = await self.session.execute(
            select(PracticeSchedule).where(PracticeSchedule.date == date)
        )
        return [PracticeScheduleSchema.model_validate(p) for p in result.scalars().all()]

    async def get_all(self) -> list[PracticeScheduleSchema]:
        result = await self.session.execute(select(PracticeSchedule))
        return [PracticeScheduleSchema.model_validate(p) for p in result.scalars().all()]

    async def get_last_practice_schedule_by_student_category_transmission(
        self,
        student_id: int,
        category_id: int,
        transmission_id: int
    ) -> PracticeScheduleSchema:
        stmt = (
            select(PracticeSchedule)
            .join(Vehicle.practice_schedules)
            .where(
                and_(
                    PracticeSchedule.student_id == student_id,
                    Vehicle.category_id == category_id,
                    Vehicle.transmission_id == transmission_id
                )
            )
            .order_by(desc(PracticeSchedule.date), desc(PracticeSchedule.end_time))
            .limit(1)
        )
        result = await self.session.execute(stmt)
        ev = result.scalar_one_or_none()
        return PracticeScheduleSchema.model_validate(ev) if ev else None

    async def create(self, data: PracticeScheduleCreateSchema) -> PracticeScheduleSchema:
        ps = PracticeSchedule(**data.model_dump())
        self.session.add(ps)
        await self.session.flush()
        await self.session.refresh(ps)
        return PracticeScheduleSchema.model_validate(ps)

    async def update(self, schedule_id: int, data: PracticeScheduleUpdateSchema) -> PracticeScheduleSchema | None:
        ps = await self.session.get(PracticeSchedule, schedule_id)
        if not ps:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(ps, field, value)
        await self.session.flush()
        await self.session.refresh(ps)
        return PracticeScheduleSchema.model_validate(ps)

    async def delete(self, schedule_id: int) -> bool:
        ps = await self.session.get(PracticeSchedule, schedule_id)
        if not ps:
            return False
        await self.session.delete(ps)
        await self.session.flush()
        return True

    async def get_by_instructor_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        instructor_id: int,
    ) -> list[PracticeScheduleSchema]:
        stmt = select(PracticeSchedule).where(
            PracticeSchedule.date >= start_date,
            PracticeSchedule.date <= end_date,
            PracticeSchedule.instructor_id == instructor_id,
        )
        result = await self.session.execute(stmt)
        return [PracticeScheduleSchema.model_validate(p) for p in result.scalars().all()]

    async def get_by_student_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        student_id: int,
    ) -> list[PracticeScheduleSchema]:
        stmt = select(PracticeSchedule).where(
            PracticeSchedule.date >= start_date,
            PracticeSchedule.date <= end_date,
            PracticeSchedule.student_id == student_id,
        )
        result = await self.session.execute(stmt)
        return [PracticeScheduleSchema.model_validate(p) for p in result.scalars().all()]

    async def get_by_vehicle_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        vehicle_id: int,
    ) -> list[PracticeScheduleSchema]:
        stmt = select(PracticeSchedule).where(
            PracticeSchedule.date >= start_date,
            PracticeSchedule.date <= end_date,
            PracticeSchedule.vehicle_id == vehicle_id,
        )
        result = await self.session.execute(stmt)
        return [PracticeScheduleSchema.model_validate(p) for p in result.scalars().all()]

    async def get_by_instructor_and_vehicles_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        instructor_id: int,
        vehicle_ids: list[int],
    ) -> list[PracticeScheduleSchema]:
        stmt = select(PracticeSchedule).where(
            PracticeSchedule.date >= start_date,
            PracticeSchedule.date <= end_date,
            or_(
                PracticeSchedule.instructor_id == instructor_id,
                PracticeSchedule.vehicle_id.in_(vehicle_ids),
            ),
        )
        result = await self.session.execute(stmt)
        return [PracticeScheduleSchema.model_validate(p) for p in result.scalars().all()]

    async def get_all_by_student_and_category_transmission(
        self,
        student_id: int,
        category_id: int,
        transmission_id: int,
    ) -> list[PracticeScheduleSchema]:
        stmt = (
            select(PracticeSchedule)
            .join(Vehicle)
            .where(
                PracticeSchedule.student_id == student_id,
                Vehicle.category_id == category_id,
                Vehicle.transmission_id == transmission_id,
            )
        )
        result = await self.session.execute(stmt)
        return [PracticeScheduleSchema.model_validate(p) for p in result.scalars().all()]
