from abc import ABC, abstractmethod
from typing import Any

from repositories import (
    AbstractUserRepository,
    AbstractStudentRepository,
    AbstractGroupRepository,
    AbstractCategoryTransmissionRepository,
    AbstractCabinetRepository,
    AbstractVehicleRepository,
    AbstractGroupScheduleRepository,
    AbstractPracticeScheduleRepository,
    AbstractTestingRepository,
)


class AbstractUnitOfWork(ABC):
    users: AbstractUserRepository
    students: AbstractStudentRepository
    groups: AbstractGroupRepository
    category_transmissions: AbstractCategoryTransmissionRepository
    cabinets: AbstractCabinetRepository
    vehicles: AbstractVehicleRepository
    group_schedules: AbstractGroupScheduleRepository
    practice_schedules: AbstractPracticeScheduleRepository
    testing: AbstractTestingRepository

    @abstractmethod
    async def __aenter__(self) -> "AbstractUnitOfWork":
        raise NotImplementedError

    @abstractmethod
    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any):
        raise NotImplementedError

    @abstractmethod
    async def commit(self):
        raise NotImplementedError

    @abstractmethod
    async def rollback(self):
        raise NotImplementedError
