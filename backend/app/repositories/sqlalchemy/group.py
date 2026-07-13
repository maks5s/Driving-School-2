from sqlalchemy import select, func, exists, literal
from sqlalchemy import asc as order_asc, desc as order_desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from core.models import GroupSchedule
from core.models.group import Group
from core.models.practice_group_study import PracticeGroupStudy
from core.models.study_plan import StudyPlan
from core.models.category import Category
from core.models.transmission import Transmission
from core.schemas.group import (
    GroupSchema,
    GroupCreateInternalSchema,
    GroupUpdateSchema,
    GroupPaginatedReadSchema,
    GroupDetailsSchema,
    GroupPracticeStudySchema,
)
from core.schemas.practice_group_study import (
    PracticeGroupStudySchema,
    PracticeGroupStudyCreateSchema,
)
from core.enums import GroupStudyStatus
from repositories.abstract.group import AbstractGroupRepository


class SQLAlchemyGroupRepository(AbstractGroupRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    # --- Group ---

    async def get_by_id(self, group_id: int) -> GroupSchema | None:
        group = await self.session.get(Group, group_id)
        return GroupSchema.model_validate(group) if group else None

    async def get_by_name(self, name: str) -> GroupSchema | None:
        result = await self.session.execute(select(Group).where(func.lower(Group.name) == name.lower()))
        group = result.scalar_one_or_none()
        return GroupSchema.model_validate(group) if group else None

    async def get_all(self) -> list[GroupSchema]:
        result = await self.session.execute(select(Group))
        return [GroupSchema.model_validate(g) for g in result.scalars().all()]

    async def create(self, data: GroupCreateInternalSchema) -> GroupSchema:
        group = Group(**data.model_dump())
        self.session.add(group)
        await self.session.flush()
        await self.session.refresh(group)
        return GroupSchema.model_validate(group)

    async def update(self, group_id: int, data: GroupUpdateSchema) -> GroupSchema | None:
        group = await self.session.get(Group, group_id)
        if not group:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(group, field, value)
        await self.session.flush()
        await self.session.refresh(group)
        return GroupSchema.model_validate(group)

    async def update_study_status(self, group_id: int, study_status: GroupStudyStatus) -> GroupSchema | None:
        group = await self.session.get(Group, group_id)
        if not group:
            return None
        group.study_status = study_status
        await self.session.flush()
        await self.session.refresh(group)
        return GroupSchema.model_validate(group)

    async def get_created_by_category_and_transmission(
        self, category_id: int, transmission_id: int
    ) -> list[GroupSchema]:
        student_count_subq = (
            select(func.count(StudyPlan.id))
            .where(StudyPlan.group_id == Group.id)
            .correlate(Group)
            .scalar_subquery()
        )
        stmt = (
            select(Group)
            .join(PracticeGroupStudy, PracticeGroupStudy.group_id == Group.id)
            .where(
                Group.category_id == category_id,
                PracticeGroupStudy.transmission_id == transmission_id,
                Group.study_status == GroupStudyStatus.CREATED,
                student_count_subq < Group.max_students,
            )
        )
        result = await self.session.execute(stmt)
        return [GroupSchema.model_validate(g) for g in result.scalars().all()]

    async def count_students_by_group(self, group_id: int) -> int:
        result = await self.session.execute(
            select(func.count(StudyPlan.id)).where(StudyPlan.group_id == group_id)
        )
        return result.scalar_one()

    # --- PracticeGroupStudy ---

    async def get_practice_study_by_ids(self, group_id: int, transmission_id: int) -> PracticeGroupStudySchema | None:
        pgs = await self.session.get(PracticeGroupStudy, (group_id, transmission_id))
        return PracticeGroupStudySchema.model_validate(pgs) if pgs else None

    async def create_practice_study(self, data: PracticeGroupStudyCreateSchema) -> PracticeGroupStudySchema:
        pgs = PracticeGroupStudy(**data.model_dump())
        self.session.add(pgs)
        await self.session.flush()
        await self.session.refresh(pgs)
        return PracticeGroupStudySchema.model_validate(pgs)

    # --- Paginated / Detail ---

    def _build_needs_schedule_col(self, group_id: int | None = None):
        ns_gs = aliased(GroupSchedule)

        target_group_id = group_id if group_id is not None else Group.id

        return (
            ~exists(
                select(literal(1))
                .select_from(ns_gs)
                .where(ns_gs.group_id == target_group_id)
            )
        ).label("needs_schedule")

    async def get_groups_paginated(
        self,
        search: str | None,
        category_id: int | None,
        study_status: GroupStudyStatus | None,
        only_without_schedule: bool,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[GroupPaginatedReadSchema], int]:
        needs_schedule_col = self._build_needs_schedule_col()
        current_students_col = (
            select(func.count(StudyPlan.id))
            .where(StudyPlan.group_id == Group.id)
            .correlate(Group)
            .scalar_subquery()
        ).label("current_students_count")

        stmt = (
            select(
                Group.id,
                Group.name,
                Category.name.label("category_name"),
                Group.created_date,
                Group.study_status,
                needs_schedule_col,
                Group.max_students,
                current_students_col,
            )
            .join(Category, Group.category_id == Category.id)
        )

        if search:
            stmt = stmt.where(Group.name.ilike(f"%{search}%"))

        if category_id is not None:
            stmt = stmt.where(Group.category_id == category_id)

        if study_status is not None:
            stmt = stmt.where(Group.study_status == study_status)

        if only_without_schedule:
            ows_gs = aliased(GroupSchedule)

            ows_no_sched = ~exists(
                select(literal(1))
                .select_from(ows_gs)
                .where(ows_gs.group_id == Group.id)
            )

            stmt = stmt.where(ows_no_sched)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.session.execute(count_stmt)).scalar_one()

        stmt = stmt.order_by(order_desc(Group.name) if sort_order == "desc" else order_asc(Group.name))
        stmt = stmt.limit(page_size).offset((page_number - 1) * page_size)

        rows = (await self.session.execute(stmt)).mappings().all()
        groups = [
            GroupPaginatedReadSchema(
                id=row["id"],
                name=row["name"],
                category_name=row["category_name"],
                created_date=row["created_date"],
                study_status=row["study_status"],
                needs_schedule=row["needs_schedule"],
                max_students=row["max_students"],
                current_students_count=row["current_students_count"],
            )
            for row in rows
        ]
        return groups, total

    async def get_group_with_practice_studies(
        self, group_id: int
    ) -> GroupDetailsSchema | None:
        group = await self.session.get(Group, group_id)
        if not group:
            return None

        needs_schedule = await self.session.scalar(
            select(self._build_needs_schedule_col(group_id=group_id))
        )

        current_students_count = await self.session.scalar(
            select(func.count(StudyPlan.id)).where(StudyPlan.group_id == group_id)
        )

        category = await self.session.get(Category, group.category_id)

        ps_stmt = (
            select(
                PracticeGroupStudy.transmission_id,
                Transmission.name.label("transmission_name"),
                PracticeGroupStudy.practice_lessons_amount,
                PracticeGroupStudy.practice_lesson_duration,
            )
            .join(Transmission, PracticeGroupStudy.transmission_id == Transmission.id)
            .where(PracticeGroupStudy.group_id == group_id)
        )
        ps_rows = (await self.session.execute(ps_stmt)).mappings().all()

        practice_studies = [
            GroupPracticeStudySchema(
                transmission_id=row["transmission_id"],
                transmission_name=row["transmission_name"],
                practice_lessons_amount=row["practice_lessons_amount"],
                practice_lesson_duration=row["practice_lesson_duration"],
            )
            for row in ps_rows
        ]

        return GroupDetailsSchema(
            id=group.id,
            name=group.name,
            category_name=category.name,
            created_date=group.created_date,
            study_status=group.study_status,
            needs_schedule=needs_schedule,
            max_students=group.max_students,
            current_students_count=current_students_count,
            theory_lessons_amount=group.theory_lessons_amount,
            theory_lesson_duration=group.theory_lesson_duration,
            practice_studies=practice_studies,
        )
