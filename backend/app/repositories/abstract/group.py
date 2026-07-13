from abc import ABC, abstractmethod

from core.schemas.group import (
    GroupSchema,
    GroupCreateInternalSchema,
    GroupUpdateSchema,
    GroupPaginatedReadSchema,
    GroupDetailsSchema,
)
from core.schemas.practice_group_study import (
    PracticeGroupStudySchema,
    PracticeGroupStudyCreateSchema,
)
from core.enums import GroupStudyStatus


class AbstractGroupRepository(ABC):
    # --- Group ---
    @abstractmethod
    async def get_by_id(self, group_id: int) -> GroupSchema | None: ...

    @abstractmethod
    async def get_by_name(self, name: str) -> GroupSchema | None: ...

    @abstractmethod
    async def get_all(self) -> list[GroupSchema]: ...

    @abstractmethod
    async def create(self, data: GroupCreateInternalSchema) -> GroupSchema: ...

    @abstractmethod
    async def update(self, group_id: int, data: GroupUpdateSchema) -> GroupSchema | None: ...

    @abstractmethod
    async def update_study_status(self, group_id: int, study_status: GroupStudyStatus) -> GroupSchema | None: ...

    # --- PracticeGroupStudy ---
    @abstractmethod
    async def get_practice_study_by_ids(self, group_id: int, transmission_id: int) -> PracticeGroupStudySchema | None: ...

    @abstractmethod
    async def create_practice_study(self, data: PracticeGroupStudyCreateSchema) -> PracticeGroupStudySchema: ...

    @abstractmethod
    async def get_created_by_category_and_transmission(
        self, category_id: int, transmission_id: int
    ) -> list[GroupSchema]: ...

    @abstractmethod
    async def count_students_by_group(self, group_id: int) -> int: ...

    # --- Paginated / Detail ---
    @abstractmethod
    async def get_groups_paginated(
        self,
        search: str | None,
        category_id: int | None,
        study_status: GroupStudyStatus | None,
        only_without_schedule: bool,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[GroupPaginatedReadSchema], int]: ...

    @abstractmethod
    async def get_group_with_practice_studies(
        self, group_id: int
    ) -> GroupDetailsSchema | None: ...
