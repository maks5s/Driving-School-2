from sqlalchemy import select, func
from sqlalchemy import asc as order_asc, desc as order_desc
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.category import Category
from core.models.transmission import Transmission
from core.models.category_transmission import CategoryTransmission
from core.models.instructor_category_transmission import InstructorCategoryTransmission
from core.schemas.category import CategorySchema, CategoryCreateSchema, CategoryUpdateSchema, CategoryPaginatedReadSchema
from core.schemas.transmission import TransmissionSchema, TransmissionCreateSchema, TransmissionUpdateSchema, TransmissionPaginatedReadSchema
from core.schemas.category_transmission import (
    CategoryTransmissionSchema,
    CategoryTransmissionCreateInternalSchema,
    CategoryTransmissionUpdateSchema,
    CategoryTransmissionPaginatedReadSchema,
    CategoryTransmissionDetailsSchema,
)
from core.schemas.instructor_category_transmission import (
    InstructorCategoryTransmissionSchema,
    InstructorCategoryTransmissionCreateSchema,
)
from repositories.abstract.category_transmission import AbstractCategoryTransmissionRepository


class SQLAlchemyCategoryTransmissionRepository(AbstractCategoryTransmissionRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    # --- Category ---

    async def get_category_by_id(self, category_id: int) -> CategorySchema | None:
        cat = await self.session.get(Category, category_id)
        return CategorySchema.model_validate(cat) if cat else None

    async def get_category_by_name(self, name: str) -> CategorySchema | None:
        result = await self.session.execute(select(Category).where(func.lower(Category.name) == name.lower()))
        cat = result.scalar_one_or_none()
        return CategorySchema.model_validate(cat) if cat else None

    async def get_all_categories(self) -> list[CategorySchema]:
        result = await self.session.execute(select(Category))
        return [CategorySchema.model_validate(c) for c in result.scalars().all()]

    async def get_active_categories(self) -> list[CategorySchema]:
        stmt = (
            select(Category)
            .join(CategoryTransmission, CategoryTransmission.category_id == Category.id)
            .where(CategoryTransmission.is_active == True)
            .distinct()
        )
        result = await self.session.execute(stmt)
        return [CategorySchema.model_validate(c) for c in result.scalars().all()]

    async def create_category(self, data: CategoryCreateSchema) -> CategorySchema:
        cat = Category(**data.model_dump())
        self.session.add(cat)
        await self.session.flush()
        await self.session.refresh(cat)
        return CategorySchema.model_validate(cat)

    async def update_category(self, category_id: int, data: CategoryUpdateSchema) -> CategorySchema | None:
        cat = await self.session.get(Category, category_id)
        if not cat:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(cat, field, value)
        await self.session.flush()
        await self.session.refresh(cat)
        return CategorySchema.model_validate(cat)

    # --- Transmission ---

    async def get_transmission_by_id(self, transmission_id: int) -> TransmissionSchema | None:
        tr = await self.session.get(Transmission, transmission_id)
        return TransmissionSchema.model_validate(tr) if tr else None

    async def get_transmission_by_name(self, name: str) -> TransmissionSchema | None:
        result = await self.session.execute(select(Transmission).where(func.lower(Transmission.name) == name.lower()))
        tr = result.scalar_one_or_none()
        return TransmissionSchema.model_validate(tr) if tr else None

    async def get_all_transmissions(self) -> list[TransmissionSchema]:
        result = await self.session.execute(select(Transmission))
        return [TransmissionSchema.model_validate(t) for t in result.scalars().all()]

    async def get_active_transmissions(self) -> list[TransmissionSchema]:
        stmt = (
            select(Transmission)
            .join(CategoryTransmission, CategoryTransmission.transmission_id == Transmission.id)
            .where(CategoryTransmission.is_active == True)
            .distinct()
        )
        result = await self.session.execute(stmt)
        return [TransmissionSchema.model_validate(t) for t in result.scalars().all()]

    async def create_transmission(self, data: TransmissionCreateSchema) -> TransmissionSchema:
        tr = Transmission(**data.model_dump())
        self.session.add(tr)
        await self.session.flush()
        await self.session.refresh(tr)
        return TransmissionSchema.model_validate(tr)

    async def update_transmission(
        self,
        transmission_id: int,
        data: TransmissionUpdateSchema
    ) -> TransmissionSchema | None:
        tr = await self.session.get(Transmission, transmission_id)
        if not tr:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(tr, field, value)
        await self.session.flush()
        await self.session.refresh(tr)
        return TransmissionSchema.model_validate(tr)

    # --- CategoryTransmission ---

    async def get_by_ids(self, category_id: int, transmission_id: int) -> CategoryTransmissionSchema | None:
        ct = await self.session.get(CategoryTransmission, (category_id, transmission_id))
        return CategoryTransmissionSchema.model_validate(ct) if ct else None

    async def get_all_by_category(self, category_id: int) -> list[CategoryTransmissionSchema]:
        result = await self.session.execute(
            select(CategoryTransmission).where(CategoryTransmission.category_id == category_id)
        )
        return [CategoryTransmissionSchema.model_validate(ct) for ct in result.scalars().all()]

    async def get_all_active(self) -> list[CategoryTransmissionSchema]:
        result = await self.session.execute(
            select(CategoryTransmission).where(CategoryTransmission.is_active == True)
        )
        return [CategoryTransmissionSchema.model_validate(ct) for ct in result.scalars().all()]

    async def get_all(self) -> list[CategoryTransmissionSchema]:
        result = await self.session.execute(select(CategoryTransmission))
        return [CategoryTransmissionSchema.model_validate(ct) for ct in result.scalars().all()]

    async def create(self, data: CategoryTransmissionCreateInternalSchema) -> CategoryTransmissionSchema:
        ct = CategoryTransmission(**data.model_dump())
        self.session.add(ct)
        await self.session.flush()
        await self.session.refresh(ct)
        return CategoryTransmissionSchema.model_validate(ct)

    async def update(
        self,
        category_id: int,
        transmission_id: int,
        data: CategoryTransmissionUpdateSchema
    ) -> CategoryTransmissionSchema | None:
        ct = await self.session.get(CategoryTransmission, (category_id, transmission_id))
        if not ct:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(ct, field, value)
        await self.session.flush()
        await self.session.refresh(ct)
        return CategoryTransmissionSchema.model_validate(ct)

    # --- InstructorCategoryTransmission ---

    async def get_instructor_qualification(
        self, instructor_id: int, category_id: int, transmission_id: int
    ) -> InstructorCategoryTransmissionSchema | None:
        ict = await self.session.get(
            InstructorCategoryTransmission, (instructor_id, category_id, transmission_id)
        )
        return InstructorCategoryTransmissionSchema.model_validate(ict) if ict else None

    async def get_instructor_qualifications(
        self, instructor_id: int
    ) -> list[InstructorCategoryTransmissionSchema]:
        result = await self.session.execute(
            select(InstructorCategoryTransmission).where(
                InstructorCategoryTransmission.instructor_id == instructor_id
            )
        )
        return [
            InstructorCategoryTransmissionSchema.model_validate(ict)
            for ict in result.scalars().all()
        ]

    async def create_instructor_qualification(
        self, data: InstructorCategoryTransmissionCreateSchema
    ) -> InstructorCategoryTransmissionSchema:
        ict = InstructorCategoryTransmission(**data.model_dump())
        self.session.add(ict)
        await self.session.flush()
        await self.session.refresh(ict)
        return InstructorCategoryTransmissionSchema.model_validate(ict)

    async def delete_instructor_qualification(
        self, instructor_id: int, category_id: int, transmission_id: int
    ) -> bool:
        ict = await self.session.get(
            InstructorCategoryTransmission, (instructor_id, category_id, transmission_id)
        )
        if not ict:
            return False
        await self.session.delete(ict)
        await self.session.flush()
        return True

    # --- Paginated ---

    async def get_categories_paginated(
        self,
        search: str | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[CategoryPaginatedReadSchema], int]:
        stmt = select(Category)
        if search:
            stmt = stmt.where(Category.name.ilike(f"%{search}%"))

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.session.execute(count_stmt)).scalar_one()

        stmt = stmt.order_by(order_desc(Category.name) if sort_order == "desc" else order_asc(Category.name))
        stmt = stmt.limit(page_size).offset((page_number - 1) * page_size)

        result = await self.session.execute(stmt)
        categories = [CategoryPaginatedReadSchema.model_validate(c) for c in result.scalars().all()]
        return categories, total

    async def get_transmissions_paginated(
        self,
        search: str | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[TransmissionPaginatedReadSchema], int]:
        stmt = select(Transmission)
        if search:
            stmt = stmt.where(Transmission.name.ilike(f"%{search}%"))

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.session.execute(count_stmt)).scalar_one()

        stmt = stmt.order_by(order_desc(Transmission.name) if sort_order == "desc" else order_asc(Transmission.name))
        stmt = stmt.limit(page_size).offset((page_number - 1) * page_size)

        result = await self.session.execute(stmt)
        transmissions = [TransmissionPaginatedReadSchema.model_validate(t) for t in result.scalars().all()]
        return transmissions, total

    async def get_category_transmissions_paginated(
        self,
        search: str | None,
        is_active: bool | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[CategoryTransmissionPaginatedReadSchema], int]:
        category_transmission_name = func.concat(
            Category.name,
            " ",
            Transmission.name
        )

        stmt = (
            select(
                CategoryTransmission.category_id,
                CategoryTransmission.transmission_id,
                category_transmission_name.label("category_transmission_name"),
                Category.theory_lessons_amount,
                Category.theory_lesson_duration,
                Category.age_to_get,
                CategoryTransmission.practice_lessons_amount,
                CategoryTransmission.practice_lesson_duration,
                CategoryTransmission.is_active,
            )
            .join(Category, CategoryTransmission.category_id == Category.id)
            .join(Transmission, CategoryTransmission.transmission_id == Transmission.id)
        )

        if search:
            stmt = stmt.where(CategoryTransmission.description.ilike(f"%{search}%"))

        if is_active is not None:
            stmt = stmt.where(CategoryTransmission.is_active == is_active)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.session.execute(count_stmt)).scalar_one()

        stmt = stmt.order_by(
            order_desc(category_transmission_name) if sort_order == "desc"
            else order_asc(category_transmission_name)
        )
        stmt = stmt.limit(page_size).offset((page_number - 1) * page_size)

        rows = (await self.session.execute(stmt)).mappings().all()
        items = [
            CategoryTransmissionPaginatedReadSchema(
                category_id=row["category_id"],
                transmission_id=row["transmission_id"],
                category_transmission_name=row["category_transmission_name"],
                theory_lessons_amount=row["theory_lessons_amount"],
                theory_lesson_duration=row["theory_lesson_duration"],
                age_to_get=row["age_to_get"],
                practice_lessons_amount=row["practice_lessons_amount"],
                practice_lesson_duration=row["practice_lesson_duration"],
                is_active=row["is_active"],
            )
            for row in rows
        ]
        return items, total

    async def get_category_transmission_details(
        self, category_id: int, transmission_id: int
    ) -> CategoryTransmissionDetailsSchema | None:
        stmt = (
            select(
                CategoryTransmission.category_id,
                CategoryTransmission.transmission_id,
                func.concat(
                    Category.name,
                    " ",
                    Transmission.name
                ).label("category_transmission_name"),
                Category.theory_lessons_amount,
                Category.theory_lesson_duration,
                Category.age_to_get,
                CategoryTransmission.practice_lessons_amount,
                CategoryTransmission.practice_lesson_duration,
                CategoryTransmission.is_active,
                CategoryTransmission.description,
            )
            .join(Category, CategoryTransmission.category_id == Category.id)
            .join(Transmission, CategoryTransmission.transmission_id == Transmission.id)
            .where(
                CategoryTransmission.category_id == category_id,
                CategoryTransmission.transmission_id == transmission_id,
            )
        )

        row = (await self.session.execute(stmt)).mappings().one_or_none()
        if not row:
            return None

        return CategoryTransmissionDetailsSchema(
            category_id=row["category_id"],
            transmission_id=row["transmission_id"],
            category_transmission_name=row["category_transmission_name"],
            theory_lessons_amount=row["theory_lessons_amount"],
            theory_lesson_duration=row["theory_lesson_duration"],
            age_to_get=row["age_to_get"],
            practice_lessons_amount=row["practice_lessons_amount"],
            practice_lesson_duration=row["practice_lesson_duration"],
            is_active=row["is_active"],
            description=row["description"],
        )
