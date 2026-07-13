from datetime import date as dt
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import Group, StudyPlan
from core.models.group_schedule import GroupSchedule
from core.schemas.group_schedule import (
    GroupScheduleSchema,
    GroupScheduleCreateSchema,
    GroupScheduleUpdateSchema,
)
from repositories.abstract.group_schedule import AbstractGroupScheduleRepository


class SQLAlchemyGroupScheduleRepository(AbstractGroupScheduleRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, schedule_id: int) -> GroupScheduleSchema | None:
        gs = await self.session.get(GroupSchedule, schedule_id)
        return GroupScheduleSchema.model_validate(gs) if gs else None

    async def get_all_by_group(self, group_id: int) -> list[GroupScheduleSchema]:
        result = await self.session.execute(
            select(GroupSchedule).where(GroupSchedule.group_id == group_id)
        )
        return [GroupScheduleSchema.model_validate(g) for g in result.scalars().all()]

    async def get_all_by_instructor(self, instructor_id: int) -> list[GroupScheduleSchema]:
        result = await self.session.execute(
            select(GroupSchedule).where(GroupSchedule.instructor_id == instructor_id)
        )
        return [GroupScheduleSchema.model_validate(g) for g in result.scalars().all()]

    async def get_all_by_date(self, date: dt) -> list[GroupScheduleSchema]:
        result = await self.session.execute(
            select(GroupSchedule).where(GroupSchedule.date == date)
        )
        return [GroupScheduleSchema.model_validate(g) for g in result.scalars().all()]

    async def get_all_by_cabinet(self, cabinet_id: int) -> list[GroupScheduleSchema]:
        result = await self.session.execute(
            select(GroupSchedule).where(GroupSchedule.cabinet_id == cabinet_id)
        )
        return [GroupScheduleSchema.model_validate(g) for g in result.scalars().all()]

    async def get_all(self) -> list[GroupScheduleSchema]:
        result = await self.session.execute(select(GroupSchedule))
        return [GroupScheduleSchema.model_validate(g) for g in result.scalars().all()]

    async def create(self, data: GroupScheduleCreateSchema) -> GroupScheduleSchema:
        gs = GroupSchedule(**data.model_dump())
        self.session.add(gs)
        await self.session.flush()
        await self.session.refresh(gs)
        return GroupScheduleSchema.model_validate(gs)

    async def update(self, schedule_id: int, data: GroupScheduleUpdateSchema) -> GroupScheduleSchema | None:
        gs = await self.session.get(GroupSchedule, schedule_id)
        if not gs:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(gs, field, value)
        await self.session.flush()
        await self.session.refresh(gs)
        return GroupScheduleSchema.model_validate(gs)

    async def delete(self, schedule_id: int) -> bool:
        gs = await self.session.get(GroupSchedule, schedule_id)
        if not gs:
            return False
        await self.session.delete(gs)
        await self.session.flush()
        return True

    async def get_by_instructor_and_cabinets_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        instructor_id: int,
        cabinet_ids: list[int],
    ) -> list[GroupScheduleSchema]:
        stmt = select(GroupSchedule).where(
            GroupSchedule.date >= start_date,
            GroupSchedule.date <= end_date,
            or_(
                GroupSchedule.instructor_id == instructor_id,
                GroupSchedule.cabinet_id.in_(cabinet_ids),
            ),
        )
        result = await self.session.execute(stmt)
        return [GroupScheduleSchema.model_validate(g) for g in result.scalars().all()]

    async def get_by_instructor_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        instructor_id: int,
    ) -> list[GroupScheduleSchema]:
        stmt = select(GroupSchedule).where(
            GroupSchedule.date >= start_date,
            GroupSchedule.date <= end_date,
            GroupSchedule.instructor_id == instructor_id,
        )
        result = await self.session.execute(stmt)
        return [GroupScheduleSchema.model_validate(g) for g in result.scalars().all()]

    async def get_by_student_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        student_id: int,
    ) -> list[GroupScheduleSchema]:
        stmt = select(GroupSchedule).join(GroupSchedule.group).join(Group.study_plans).where(
            GroupSchedule.date >= start_date,
            GroupSchedule.date <= end_date,
            StudyPlan.student_id == student_id,
        )
        result = await self.session.execute(stmt)
        return [GroupScheduleSchema.model_validate(g) for g in result.scalars().all()]

    async def get_by_group_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        group_id: int,
    ) -> list[GroupScheduleSchema]:
        stmt = select(GroupSchedule).where(
            GroupSchedule.date >= start_date,
            GroupSchedule.date <= end_date,
            GroupSchedule.group_id == group_id,
        )
        result = await self.session.execute(stmt)
        return [GroupScheduleSchema.model_validate(g) for g in result.scalars().all()]

    async def get_by_cabinet_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        cabinet_id: int,
    ) -> list[GroupScheduleSchema]:
        stmt = select(GroupSchedule).where(
            GroupSchedule.date >= start_date,
            GroupSchedule.date <= end_date,
            GroupSchedule.cabinet_id == cabinet_id,
        )
        result = await self.session.execute(stmt)
        return [GroupScheduleSchema.model_validate(g) for g in result.scalars().all()]
