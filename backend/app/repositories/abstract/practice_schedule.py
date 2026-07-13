from abc import ABC, abstractmethod
from datetime import date as dt

from core.schemas.practice_schedule import (
    PracticeScheduleSchema,
    PracticeScheduleCreateSchema,
    PracticeScheduleUpdateSchema,
)


class AbstractPracticeScheduleRepository(ABC):
    @abstractmethod
    async def get_by_id(self, schedule_id: int) -> PracticeScheduleSchema | None: ...

    @abstractmethod
    async def get_all_by_student(self, student_id: int) -> list[PracticeScheduleSchema]: ...

    @abstractmethod
    async def get_all_by_instructor(self, instructor_id: int) -> list[PracticeScheduleSchema]: ...

    @abstractmethod
    async def get_all_by_vehicle(self, vehicle_id: int) -> list[PracticeScheduleSchema]: ...

    @abstractmethod
    async def get_all_by_date(self, date: dt) -> list[PracticeScheduleSchema]: ...

    @abstractmethod
    async def get_all(self) -> list[PracticeScheduleSchema]: ...

    @abstractmethod
    async def get_last_practice_schedule_by_student_category_transmission(
        self,
        student_id: int,
        category_id: int,
        transmission_id: int
    ) -> PracticeScheduleSchema | None: ...

    @abstractmethod
    async def create(self, data: PracticeScheduleCreateSchema) -> PracticeScheduleSchema: ...

    @abstractmethod
    async def update(self, schedule_id: int, data: PracticeScheduleUpdateSchema) -> PracticeScheduleSchema | None: ...

    @abstractmethod
    async def delete(self, schedule_id: int) -> bool: ...

    @abstractmethod
    async def get_by_instructor_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        instructor_id: int,
    ) -> list[PracticeScheduleSchema]: ...

    @abstractmethod
    async def get_by_student_in_date_range(
            self,
            start_date: dt,
            end_date: dt,
            student_id: int,
    ) -> list[PracticeScheduleSchema]: ...

    @abstractmethod
    async def get_by_vehicle_in_date_range(
            self,
            start_date: dt,
            end_date: dt,
            vehicle_id: int,
    ) -> list[PracticeScheduleSchema]: ...

    @abstractmethod
    async def get_by_instructor_and_vehicles_in_date_range(
        self,
        start_date: dt,
        end_date: dt,
        instructor_id: int,
        vehicle_ids: list[int],
    ) -> list[PracticeScheduleSchema]: ...

    @abstractmethod
    async def get_all_by_student_and_category_transmission(
        self,
        student_id: int,
        category_id: int,
        transmission_id: int,
    ) -> list[PracticeScheduleSchema]: ...
