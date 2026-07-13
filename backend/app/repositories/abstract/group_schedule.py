from abc import ABC, abstractmethod
from datetime import date as dt

from core.schemas.group_schedule import (
    GroupScheduleSchema,
    GroupScheduleCreateSchema,
    GroupScheduleUpdateSchema,
)


class AbstractGroupScheduleRepository(ABC):
    @abstractmethod
    async def get_by_id(self, schedule_id: int) -> GroupScheduleSchema | None: ...

    @abstractmethod
    async def get_all_by_group(self, group_id: int) -> list[GroupScheduleSchema]: ...

    @abstractmethod
    async def get_all_by_instructor(self, instructor_id: int) -> list[GroupScheduleSchema]: ...

    @abstractmethod
    async def get_all_by_date(self, date: dt) -> list[GroupScheduleSchema]: ...

    @abstractmethod
    async def get_all_by_cabinet(self, cabinet_id: int) -> list[GroupScheduleSchema]: ...

    @abstractmethod
    async def get_all(self) -> list[GroupScheduleSchema]: ...

    @abstractmethod
    async def create(self, data: GroupScheduleCreateSchema) -> GroupScheduleSchema: ...

    @abstractmethod
    async def update(self, schedule_id: int, data: GroupScheduleUpdateSchema) -> GroupScheduleSchema | None: ...

    @abstractmethod
    async def delete(self, schedule_id: int) -> bool: ...

    @abstractmethod
    async def get_by_instructor_and_cabinets_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        instructor_id: int,
        cabinet_ids: list[int],
    ) -> list[GroupScheduleSchema]: ...

    @abstractmethod
    async def get_by_instructor_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        instructor_id: int,
    ) -> list[GroupScheduleSchema]: ...

    @abstractmethod
    async def get_by_student_in_date_range(
            self,
            start_date: dt,
            end_date: dt,
            student_id: int,
    ) -> list[GroupScheduleSchema]: ...

    @abstractmethod
    async def get_by_group_in_date_range(
            self,
            start_date: dt,
            end_date: dt,
            group_id: int,
    ) -> list[GroupScheduleSchema]: ...

    @abstractmethod
    async def get_by_cabinet_in_date_range(
            self,
            start_date: dt,
            end_date: dt,
            cabinet_id: int,
    ) -> list[GroupScheduleSchema]: ...
