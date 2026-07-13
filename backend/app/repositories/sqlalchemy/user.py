from sqlalchemy import select, delete, desc, and_, or_, func, exists, literal
from sqlalchemy import asc as order_asc, desc as order_desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from core.models import Category, Transmission
from core.models.user import User
from core.models.role import Role
from core.models.email_verification import EmailVerification
from core.models.instructor_category_transmission import InstructorCategoryTransmission
from core.models.category_transmission import CategoryTransmission
from core.schemas.user import (
    UserSchema,
    UserCreateInternalSchema,
    UserUpdateInternalSchema,
)
from core.schemas.role import RoleSchema
from core.schemas.email_verification import EmailVerificationSchema, EmailVerificationCreateSchema
from core.schemas.instructor import (
    InstructorPaginatedReadSchema,
    InstructorDetailsSchema,
    InstructorQualificationSchema,
)
from repositories.abstract.user import AbstractUserRepository


class SQLAlchemyUserRepository(AbstractUserRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    # --- User ---

    async def get_by_id(self, user_id: int) -> UserSchema | None:
        user = await self.session.get(User, user_id)
        return UserSchema.model_validate(user) if user else None

    async def get_by_email(self, email: str) -> UserSchema | None:
        result = await self.session.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        return UserSchema.model_validate(user) if user else None

    async def get_all_by_role_id(self, role_id: int) -> list[UserSchema]:
        result = await self.session.execute(select(User).where(User.role_id == role_id))
        return [UserSchema.model_validate(u) for u in result.scalars().all()]

    async def get_all_active_by_role_id(self, role_id: int) -> list[UserSchema]:
        result = await self.session.execute(
            select(User)
            .where(User.role_id == role_id, User.is_active == True)
        )
        return [UserSchema.model_validate(u) for u in result.scalars().all()]

    async def get_all_verified_by_role_id(self, role_id: int) -> list[UserSchema]:
        result = await self.session.execute(
            select(User)
            .where(User.role_id == role_id, User.is_email_verified == True)
        )
        return [UserSchema.model_validate(u) for u in result.scalars().all()]

    async def create(self, data: UserCreateInternalSchema) -> UserSchema:
        user = User(**data.model_dump())
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return UserSchema.model_validate(user)

    async def update(self, user_id: int, data: UserUpdateInternalSchema) -> UserSchema | None:
        user = await self.session.get(User, user_id)
        if not user:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        await self.session.flush()
        await self.session.refresh(user)
        return UserSchema.model_validate(user)

    # --- Role ---

    async def get_role_by_id(self, role_id: int) -> RoleSchema | None:
        role = await self.session.get(Role, role_id)
        return RoleSchema.model_validate(role) if role else None

    async def get_role_by_name(self, name: str) -> RoleSchema | None:
        result = await self.session.execute(select(Role).where(func.lower(Role.name) == name.lower()))
        role = result.scalar_one_or_none()
        return RoleSchema.model_validate(role) if role else None

    # --- EmailVerification ---

    async def get_verification_by_id(self, verification_id: int) -> EmailVerificationSchema | None:
        ev = await self.session.get(EmailVerification, verification_id)
        return EmailVerificationSchema.model_validate(ev) if ev else None

    async def get_verification_by_token(self, token: str) -> EmailVerificationSchema | None:
        result = await self.session.execute(
            select(EmailVerification).where(EmailVerification.token == token)
        )
        ev = result.scalar_one_or_none()
        return EmailVerificationSchema.model_validate(ev) if ev else None

    async def get_last_verification_by_user(self, user_id: int) -> EmailVerificationSchema:
        stmt = (
            select(EmailVerification)
            .where(EmailVerification.user_id == user_id)
            .order_by(desc(EmailVerification.issue_at))
            .limit(1)
        )
        result = await self.session.execute(stmt)
        ev = result.scalar_one_or_none()
        return EmailVerificationSchema.model_validate(ev) if ev else None

    async def create_verification(self, data: EmailVerificationCreateSchema) -> EmailVerificationSchema:
        ev = EmailVerification(**data.model_dump())
        self.session.add(ev)
        await self.session.flush()
        await self.session.refresh(ev)
        return EmailVerificationSchema.model_validate(ev)

    async def delete_verification(self, verification_id: int) -> bool:
        ev = await self.session.get(EmailVerification, verification_id)
        if not ev:
            return False
        await self.session.delete(ev)
        await self.session.flush()
        return True

    async def delete_verifications_by_user(self, user_id: int) -> None:
        await self.session.execute(
            delete(EmailVerification).where(EmailVerification.user_id == user_id)
        )
        await self.session.flush()

    # --- Instructor Paginated ---

    async def get_instructors_paginated(
        self,
        instructor_role_id: int,
        search: str | None,
        category_id: int | None,
        transmission_id: int | None,
        sort_by: str,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[InstructorPaginatedReadSchema], int]:
        stmt = (
            select(
                User.id.label("instructor_id"),
                User.email,
                User.first_name,
                User.last_name,
                User.patronymic,
                User.birthday,
                User.is_active,
                User.is_email_verified,
            )
            .where(User.role_id == instructor_role_id)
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
            ict = aliased(InstructorCategoryTransmission)
            stmt = stmt.where(
                exists(
                    select(literal(1))
                    .select_from(ict)
                    .where(
                        ict.instructor_id == User.id,
                        ict.category_id == category_id,
                        ict.transmission_id == transmission_id,
                    )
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
        instructors = [
            InstructorPaginatedReadSchema(
                instructor_id=row["instructor_id"],
                email=row["email"],
                first_name=row["first_name"],
                last_name=row["last_name"],
                patronymic=row["patronymic"],
                birthday=row["birthday"],
                is_active=row["is_active"],
                is_email_verified=row["is_email_verified"],
            )
            for row in rows
        ]
        return instructors, total

    async def get_instructors_by_category(
        self,
        instructor_role_id: int,
        category_id: int,
    ) -> list[UserSchema]:
        ict = aliased(InstructorCategoryTransmission)
        stmt = (
            select(User)
            .where(
                User.role_id == instructor_role_id,
                User.is_email_verified == True,
                exists(
                    select(literal(1))
                    .select_from(ict)
                    .where(
                        ict.instructor_id == User.id,
                        ict.category_id == category_id,
                    )
                ),
            )
            .order_by(User.last_name)
        )
        users = (await self.session.execute(stmt)).scalars().all()
        return [UserSchema.model_validate(u) for u in users]

    async def get_instructors_by_qualification(
        self,
        instructor_role_id: int,
        category_id: int,
        transmission_id: int,
    ) -> list[UserSchema]:
        ict = aliased(InstructorCategoryTransmission)
        stmt = (
            select(User)
            .where(
                User.role_id == instructor_role_id,
                User.is_email_verified == True,
                exists(
                    select(literal(1))
                    .select_from(ict)
                    .where(
                        ict.instructor_id == User.id,
                        ict.category_id == category_id,
                        ict.transmission_id == transmission_id,
                    )
                ),
            )
            .order_by(User.last_name)
        )
        users = (await self.session.execute(stmt)).scalars().all()
        return [UserSchema.model_validate(u) for u in users]

    async def get_instructor_with_qualifications(
        self, instructor_id: int
    ) -> InstructorDetailsSchema | None:
        user = await self.session.get(User, instructor_id)
        if not user:
            return None

        qual_stmt = (
            select(
                InstructorCategoryTransmission.category_id,
                InstructorCategoryTransmission.transmission_id,
                func.concat(
                    Category.name,
                    " ",
                    Transmission.name
                ).label("category_transmission_name"),
            )
            .join(
                Category, Category.id == InstructorCategoryTransmission.category_id,
            )
            .join(
                Transmission, Transmission.id == InstructorCategoryTransmission.transmission_id,
            )
            .where(InstructorCategoryTransmission.instructor_id == instructor_id)
        )

        qual_rows = (await self.session.execute(qual_stmt)).mappings().all()
        qualifications = [
            InstructorQualificationSchema(
                category_id=row["category_id"],
                transmission_id=row["transmission_id"],
                category_transmission_name=row["category_transmission_name"],
            )
            for row in qual_rows
        ]

        return InstructorDetailsSchema(
            instructor_id=user.id,
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            patronymic=user.patronymic,
            birthday=user.birthday,
            is_active=user.is_active,
            is_email_verified=user.is_email_verified,
            qualifications=qualifications,
        )
