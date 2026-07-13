from sqlalchemy import select, and_, or_, func, exists, literal, case
from sqlalchemy import asc as order_asc, desc as order_desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from core.models import Category, Transmission
from core.models.study_request import StudyRequest
from core.models.study_plan import StudyPlan
from core.models.user import User
from core.models.group import Group
from core.models.category_transmission import CategoryTransmission
from core.models.practice_schedule import PracticeSchedule
from core.models.vehicle import Vehicle
from core.schemas.study_request import (
    StudyRequestSchema,
    StudyRequestCreateSchema,
    StudyRequestUpdateSchema,
    StudyRequestPaginatedReadSchema,
)
from core.schemas.study_plan import (
    StudyPlanSchema,
    StudyPlanCreateSchema,
    StudyPlanUpdateSchema,
)
from core.schemas.student import (
    StudentPaginatedReadSchema,
    StudentStudyPlanSchema,
    StudentDetailsSchema,
)
from core.enums import StudyRequestStatus
from repositories.abstract.student import AbstractStudentRepository


class SQLAlchemyStudentRepository(AbstractStudentRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    # --- StudyRequest ---

    async def get_request_by_id(self, request_id: int) -> StudyRequestSchema | None:
        req = await self.session.get(StudyRequest, request_id)
        return StudyRequestSchema.model_validate(req) if req else None

    async def get_requests_by_student(self, student_id: int) -> list[StudyRequestSchema]:
        result = await self.session.execute(
            select(StudyRequest)
            .where(StudyRequest.student_id == student_id)
            .order_by(StudyRequest.id.desc())
        )
        return [StudyRequestSchema.model_validate(r) for r in result.scalars().all()]

    async def get_pending_request_by_student(
        self,
        student_id: int
    ) -> StudyRequestSchema:
        result = await self.session.execute(
            select(StudyRequest).where(
                and_(
                    StudyRequest.student_id == student_id,
                    StudyRequest.request_status == StudyRequestStatus.PENDING
                )
            )
        )
        req = result.scalar_one_or_none()
        return StudyRequestSchema.model_validate(req) if req else None

    async def get_accepted_request_by_student_category_transmission(
        self,
        student_id: int,
        category_id: int,
        transmission_id: int
    ) -> StudyRequestSchema:
        result = await self.session.execute(
            select(StudyRequest).where(
                and_(
                    StudyRequest.student_id == student_id,
                    StudyRequest.request_status == StudyRequestStatus.ACCEPTED,
                    StudyRequest.category_id == category_id,
                    StudyRequest.transmission_id == transmission_id
                )
            )
        )
        req = result.scalar_one_or_none()
        return StudyRequestSchema.model_validate(req) if req else None

    async def create_request(self, data: StudyRequestCreateSchema) -> StudyRequestSchema:
        req = StudyRequest(**data.model_dump())
        self.session.add(req)
        await self.session.flush()
        await self.session.refresh(req)
        return StudyRequestSchema.model_validate(req)

    async def update_request(self, request_id: int, data: StudyRequestUpdateSchema) -> StudyRequestSchema | None:
        req = await self.session.get(StudyRequest, request_id)
        if not req:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(req, field, value)
        await self.session.flush()
        await self.session.refresh(req)
        return StudyRequestSchema.model_validate(req)

    # --- StudyPlan ---

    async def get_plan_by_id(self, plan_id: int) -> StudyPlanSchema | None:
        plan = await self.session.get(StudyPlan, plan_id)
        return StudyPlanSchema.model_validate(plan) if plan else None

    async def get_plan_by_student_category_transmission(
        self,
        student_id: int,
        category_id: int,
        transmission_id: int
    ) -> StudyPlanSchema | None:
        result = await self.session.execute(
            select(StudyPlan).where(
                StudyPlan.student_id == student_id,
                StudyPlan.category_id == category_id,
                StudyPlan.transmission_id == transmission_id
            )
        )
        plan = result.scalar_one_or_none()
        return StudyPlanSchema.model_validate(plan) if plan else None

    async def get_not_finished_plan_by_student(self, student_id: int) -> StudyPlanSchema | None:
        result = await self.session.execute(
            select(StudyPlan).where(
                StudyPlan.student_id == student_id,
                StudyPlan.passed_practice == False,
            )
        )
        plan = result.scalar_one_or_none()
        return StudyPlanSchema.model_validate(plan) if plan else None

    async def create_plan(self, data: StudyPlanCreateSchema) -> StudyPlanSchema:
        plan = StudyPlan(**data.model_dump())
        self.session.add(plan)
        await self.session.flush()
        await self.session.refresh(plan)
        return StudyPlanSchema.model_validate(plan)

    async def update_plan(self, plan_id: int, data: StudyPlanUpdateSchema) -> StudyPlanSchema | None:
        plan = await self.session.get(StudyPlan, plan_id)
        if not plan:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(plan, field, value)
        await self.session.flush()
        await self.session.refresh(plan)
        return StudyPlanSchema.model_validate(plan)

    # --- Paginated / Detail ---

    def _build_needs_practice_col(self, category_id: int | None, transmission_id: int | None):
        np_sp = aliased(StudyPlan)
        np_ps = aliased(PracticeSchedule)
        np_v = aliased(Vehicle)

        no_sched = ~exists(
            select(literal(1))
            .select_from(np_ps)
            .join(np_v, np_ps.vehicle_id == np_v.id)
            .where(
                np_ps.student_id == np_sp.student_id,
                np_v.category_id == np_sp.category_id,
                np_v.transmission_id == np_sp.transmission_id,
            )
        )

        conds = [
            np_sp.student_id == User.id,
            np_sp.passed_theory == True,
            np_sp.passed_practice == False,
            no_sched,
        ]
        if category_id is not None:
            conds.extend([
                np_sp.category_id == category_id,
                np_sp.transmission_id == transmission_id,
            ])

        return exists(
            select(literal(1))
            .select_from(np_sp)
            .where(and_(*conds))
        ).label("needs_practice")

    async def get_students_paginated(
        self,
        student_role_id: int,
        search: str | None,
        category_id: int | None,
        transmission_id: int | None,
        is_studying: bool | None,
        only_without_schedule: bool,
        sort_by: str,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[StudentPaginatedReadSchema], int]:
        needs_practice_col = self._build_needs_practice_col(category_id, transmission_id)

        stmt = (
            select(
                User.id.label("student_id"),
                User.email,
                User.first_name,
                User.last_name,
                User.patronymic,
                User.birthday,
                User.is_active,
                User.is_email_verified,
                needs_practice_col,
            )
            .where(User.role_id == student_role_id)
        )

        if search:
            like = f"%{search}%"
            stmt = stmt.where(
                or_(
                    User.email.ilike(like),
                    User.last_name.ilike(like),
                    User.first_name.ilike(like),
                    User.patronymic.ilike(like),
                )
            )

        if category_id is not None:
            ct_sp = aliased(StudyPlan)
            stmt = stmt.where(
                exists(
                    select(literal(1))
                    .select_from(ct_sp)
                    .where(
                        ct_sp.student_id == User.id,
                        ct_sp.category_id == category_id,
                        ct_sp.transmission_id == transmission_id,
                    )
                )
            )

        if is_studying is not None and is_studying:
            is_sp = aliased(StudyPlan)
            is_conds = [
                is_sp.student_id == User.id,
                is_sp.passed_practice == False,
            ]
            if category_id is not None:
                is_conds.extend([
                    is_sp.category_id == category_id,
                    is_sp.transmission_id == transmission_id,
                ])
            stmt = stmt.where(
                exists(
                    select(literal(1))
                    .select_from(is_sp)
                    .where(and_(*is_conds))
                )
            )

        if only_without_schedule:
            ows_sp = aliased(StudyPlan)
            ows_ps = aliased(PracticeSchedule)
            ows_v = aliased(Vehicle)

            ows_no_sched = ~exists(
                select(literal(1))
                .select_from(ows_ps)
                .join(ows_v, ows_ps.vehicle_id == ows_v.id)
                .where(
                    ows_ps.student_id == ows_sp.student_id,
                    ows_v.category_id == ows_sp.category_id,
                    ows_v.transmission_id == ows_sp.transmission_id,
                )
            )

            ows_conds = [
                ows_sp.student_id == User.id,
                ows_sp.passed_theory == True,
                ows_sp.passed_practice == False,
                ows_no_sched,
            ]
            if category_id is not None:
                ows_conds.extend([
                    ows_sp.category_id == category_id,
                    ows_sp.transmission_id == transmission_id,
                ])

            stmt = stmt.where(
                exists(
                    select(literal(1))
                    .select_from(ows_sp)
                    .where(and_(*ows_conds))
                )
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.session.execute(count_stmt)).scalar_one()

        sort_col_map = {
            "email": User.email,
            "last_name": User.last_name,
            "first_name": User.first_name,
        }
        sort_col = sort_col_map.get(sort_by, User.last_name)
        stmt = stmt.order_by(order_desc(sort_col) if sort_order == "desc" else order_asc(sort_col))
        stmt = stmt.limit(page_size).offset((page_number - 1) * page_size)

        rows = (await self.session.execute(stmt)).mappings().all()

        students = [
            StudentPaginatedReadSchema(
                student_id=row["student_id"],
                email=row["email"],
                first_name=row["first_name"],
                last_name=row["last_name"],
                patronymic=row["patronymic"],
                birthday=row["birthday"],
                is_active=row["is_active"],
                is_email_verified=row["is_email_verified"],
                needs_practice=row["needs_practice"],
            )
            for row in rows
        ]

        return students, total

    async def get_student_with_plans(self, student_id: int) -> StudentDetailsSchema | None:
        user = await self.session.get(User, student_id)
        if not user:
            return None

        ps_sub = aliased(PracticeSchedule)
        v_sub = aliased(Vehicle)

        has_practice_col = exists(
            select(literal(1))
            .select_from(ps_sub)
            .join(v_sub, ps_sub.vehicle_id == v_sub.id)
            .where(
                ps_sub.student_id == student_id,
                v_sub.category_id == StudyPlan.category_id,
                v_sub.transmission_id == StudyPlan.transmission_id,
            )
        ).label("has_practice_schedule")

        plans_stmt = (
            select(
                StudyPlan.id,
                StudyPlan.group_id,
                Group.name.label("group_name"),
                StudyPlan.category_id,
                StudyPlan.transmission_id,
                func.concat(
                    Category.name,
                    " ",
                    Transmission.name
                ).label("category_transmission_name"),
                StudyPlan.passed_theory,
                StudyPlan.passed_practice,
                has_practice_col,
            )
            .join(Group, StudyPlan.group_id == Group.id)
            .join(Category, StudyPlan.category_id == Category.id)
            .join(Transmission, StudyPlan.transmission_id == Transmission.id)
            .join(
                CategoryTransmission,
                and_(
                    CategoryTransmission.category_id == StudyPlan.category_id,
                    CategoryTransmission.transmission_id == StudyPlan.transmission_id,
                ),
            )
            .where(StudyPlan.student_id == student_id)
        )

        plan_rows = (await self.session.execute(plans_stmt)).mappings().all()

        study_plans = [
            StudentStudyPlanSchema(
                id=row["id"],
                group_id=row["group_id"],
                group_name=row["group_name"],
                category_id=row["category_id"],
                transmission_id=row["transmission_id"],
                category_transmission_name=row["category_transmission_name"],
                passed_theory=row["passed_theory"],
                passed_practice=row["passed_practice"],
                has_practice_schedule=row["has_practice_schedule"],
            )
            for row in plan_rows
        ]

        needs_practice = any(
            p.passed_theory and not p.passed_practice and not p.has_practice_schedule
            for p in study_plans
        )

        return StudentDetailsSchema(
            student_id=user.id,
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            patronymic=user.patronymic,
            birthday=user.birthday,
            is_active=user.is_active,
            is_email_verified=user.is_email_verified,
            needs_practice=needs_practice,
            study_plans=study_plans,
        )

    # --- StudyRequests Paginated ---

    async def get_requests_paginated(
        self,
        request_status: StudyRequestStatus | None,
        page_size: int,
        page_number: int,
    ) -> tuple[list[StudyRequestPaginatedReadSchema], int]:
        stmt = (
            select(
                StudyRequest.id,
                StudyRequest.student_id,
                StudyRequest.category_id,
                StudyRequest.transmission_id,
                StudyRequest.request_status,
                User.email,
                func.concat(
                    User.last_name,
                    " ",
                    func.substr(User.first_name, 1, 1),
                    ".",
                    case(
                        (
                            User.patronymic.isnot(None),
                            func.concat(
                                " ",
                                func.substr(User.patronymic, 1, 1),
                                "."
                            )
                        ),
                        else_=""
                    )
                ).label("student_initials"),
                func.concat(
                    Category.name,
                    " ",
                    Transmission.name
                ).label("category_transmission_name"),
            )
            .join(User, StudyRequest.student_id == User.id)
            .join(Category, Category.id == StudyRequest.category_id)
            .join(Transmission, Transmission.id == StudyRequest.transmission_id)
        )

        if request_status is not None:
            stmt = stmt.where(StudyRequest.request_status == request_status)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.session.execute(count_stmt)).scalar_one()

        stmt = stmt.order_by(order_desc(StudyRequest.id))
        stmt = stmt.limit(page_size).offset((page_number - 1) * page_size)

        rows = (await self.session.execute(stmt)).mappings().all()
        items = [
            StudyRequestPaginatedReadSchema(
                id=row["id"],
                student_id=row["student_id"],
                category_id=row["category_id"],
                transmission_id=row["transmission_id"],
                request_status=row["request_status"],
                email=row["email"],
                student_initials=row["student_initials"],
                category_transmission_name=row["category_transmission_name"],
            )
            for row in rows
        ]
        return items, total
