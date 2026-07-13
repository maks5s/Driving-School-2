from sqlalchemy import delete, func, select, case
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.testing import Testing
from core.models.testing_theme import TestingTheme
from core.models.user_test_answer import UserTestAnswer
from core.schemas.testing import (
    TestingCreateSchema,
    TestingSchema,
    TestingThemeSchema,
    TestingThemeStatsSchema,
)
from repositories.abstract.testing import AbstractTestingRepository


class SQLAlchemyTestingRepository(AbstractTestingRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    # --- Testing ---

    async def create_bulk(self, items: list[TestingCreateSchema]) -> list[TestingSchema]:
        questions = [Testing(**item.model_dump()) for item in items]
        self.session.add_all(questions)
        await self.session.flush()
        for q in questions:
            await self.session.refresh(q)
        return [TestingSchema.model_validate(q) for q in questions]

    async def delete_all(self) -> None:
        await self.session.execute(delete(Testing))
        await self.session.flush()

    async def get_random(self, count: int) -> list[TestingSchema]:
        result = await self.session.execute(
            select(Testing).order_by(func.random()).limit(count)
        )
        return [TestingSchema.model_validate(q) for q in result.scalars().all()]

    async def get_by_id(self, test_id: int) -> TestingSchema | None:
        result = await self.session.execute(select(Testing).where(Testing.id == test_id))
        q = result.scalar_one_or_none()
        return TestingSchema.model_validate(q) if q else None

    async def get_by_theme(self, theme_id: int) -> list[TestingSchema]:
        result = await self.session.execute(
            select(Testing).where(Testing.theme_id == theme_id)
        )
        return [TestingSchema.model_validate(q) for q in result.scalars().all()]

    async def get_unanswered_by_theme(self, theme_id: int, user_id: int) -> list[TestingSchema]:
        answered_ids = select(UserTestAnswer.test_id).where(UserTestAnswer.user_id == user_id)
        result = await self.session.execute(
            select(Testing).where(
                Testing.theme_id == theme_id,
                Testing.id.not_in(answered_ids),
            )
        )
        return [TestingSchema.model_validate(q) for q in result.scalars().all()]

    async def get_incorrect_by_theme(self, theme_id: int, user_id: int) -> list[TestingSchema]:
        incorrect_ids = select(UserTestAnswer.test_id).where(
            UserTestAnswer.user_id == user_id,
            UserTestAnswer.correct == False,  # noqa: E712
        )
        result = await self.session.execute(
            select(Testing).where(
                Testing.theme_id == theme_id,
                Testing.id.in_(incorrect_ids),
            )
        )
        return [TestingSchema.model_validate(q) for q in result.scalars().all()]

    # --- Themes ---

    async def create_theme(self, name: str) -> TestingThemeSchema:
        theme = TestingTheme(name=name)
        self.session.add(theme)
        await self.session.flush()
        await self.session.refresh(theme)
        return TestingThemeSchema.model_validate(theme)

    async def delete_all_themes(self) -> None:
        await self.session.execute(delete(TestingTheme))
        await self.session.flush()

    async def get_all_themes(self) -> list[TestingThemeSchema]:
        result = await self.session.execute(select(TestingTheme).order_by(TestingTheme.id))
        return [TestingThemeSchema.model_validate(t) for t in result.scalars().all()]

    # --- User answers ---

    async def submit_answer(self, test_id: int, theme_id: int, user_id: int, correct: bool) -> None:
        result = await self.session.execute(
            select(UserTestAnswer).where(
                UserTestAnswer.user_id == user_id,
                UserTestAnswer.test_id == test_id,
            )
        )
        existing = result.scalar_one_or_none()

        if existing is None:
            self.session.add(UserTestAnswer(
                test_id=test_id, theme_id=theme_id, user_id=user_id, correct=correct,
            ))
        elif not existing.correct and correct:
            existing.correct = True

    async def delete_all_answers(self) -> None:
        await self.session.execute(delete(UserTestAnswer))
        await self.session.flush()

    async def get_theme_stats(self, user_id: int) -> list[TestingThemeStatsSchema]:
        total_subq = (
            select(Testing.theme_id, func.count(Testing.id).label('total'))
            .group_by(Testing.theme_id)
            .subquery()
        )
        answered_subq = (
            select(
                UserTestAnswer.theme_id,
                func.count(UserTestAnswer.id).label('answered'),
                func.count(case((UserTestAnswer.correct == False, 1))).label('incorrect'),  # noqa: E712
            )
            .where(UserTestAnswer.user_id == user_id)
            .group_by(UserTestAnswer.theme_id)
            .subquery()
        )
        result = await self.session.execute(
            select(
                TestingTheme.id.label('theme_id'),
                TestingTheme.name.label('theme_name'),
                func.coalesce(total_subq.c.total, 0).label('total'),
                func.coalesce(answered_subq.c.answered, 0).label('answered'),
                func.coalesce(answered_subq.c.incorrect, 0).label('incorrect'),
            )
            .outerjoin(total_subq, total_subq.c.theme_id == TestingTheme.id)
            .outerjoin(answered_subq, answered_subq.c.theme_id == TestingTheme.id)
            .order_by(TestingTheme.id)
        )
        rows = result.all()
        return [
            TestingThemeStatsSchema(
                theme_id=row.theme_id,
                theme_name=row.theme_name,
                total=row.total,
                answered=row.answered,
                unanswered=row.total - row.answered,
                incorrect=row.incorrect,
            )
            for row in rows
        ]
