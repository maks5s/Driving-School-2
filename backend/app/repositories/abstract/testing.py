from abc import ABC, abstractmethod

from core.schemas.testing import (
    TestingCreateSchema,
    TestingSchema,
    TestingThemeSchema,
    TestingThemeStatsSchema,
)


class AbstractTestingRepository(ABC):
    # --- Testing ---
    @abstractmethod
    async def create_bulk(self, items: list[TestingCreateSchema]) -> list[TestingSchema]: ...

    @abstractmethod
    async def delete_all(self) -> None: ...

    @abstractmethod
    async def get_random(self, count: int) -> list[TestingSchema]: ...

    @abstractmethod
    async def get_by_id(self, test_id: int) -> TestingSchema | None: ...

    @abstractmethod
    async def get_by_theme(self, theme_id: int) -> list[TestingSchema]: ...

    @abstractmethod
    async def get_unanswered_by_theme(self, theme_id: int, user_id: int) -> list[TestingSchema]: ...

    @abstractmethod
    async def get_incorrect_by_theme(self, theme_id: int, user_id: int) -> list[TestingSchema]: ...

    # --- Themes ---
    @abstractmethod
    async def create_theme(self, name: str) -> TestingThemeSchema: ...

    @abstractmethod
    async def delete_all_themes(self) -> None: ...

    @abstractmethod
    async def get_all_themes(self) -> list[TestingThemeSchema]: ...

    # --- User answers ---
    @abstractmethod
    async def submit_answer(self, test_id: int, theme_id: int, user_id: int, correct: bool) -> None: ...

    @abstractmethod
    async def delete_all_answers(self) -> None: ...

    @abstractmethod
    async def get_theme_stats(self, user_id: int) -> list[TestingThemeStatsSchema]: ...
