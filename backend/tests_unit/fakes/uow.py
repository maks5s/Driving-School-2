"""Fake Unit of Work for unit testing."""
from typing import Any

from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from fakes.repositories import (
    FakeUserRepository,
    FakeStudentRepository,
    FakeGroupRepository,
    FakeCategoryTransmissionRepository,
    FakeCabinetRepository,
    FakeVehicleRepository,
    FakeGroupScheduleRepository,
    FakePracticeScheduleRepository,
    FakeTestingRepository,
)


class FakeUnitOfWork(AbstractUnitOfWork):
    def __init__(self):
        self.users = FakeUserRepository()
        self.students = FakeStudentRepository()
        self.groups = FakeGroupRepository()
        self.category_transmissions = FakeCategoryTransmissionRepository()
        self.cabinets = FakeCabinetRepository()
        self.vehicles = FakeVehicleRepository()
        self.group_schedules = FakeGroupScheduleRepository()
        self.practice_schedules = FakePracticeScheduleRepository()
        self.testing = FakeTestingRepository()

    async def __aenter__(self) -> "FakeUnitOfWork":
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        pass

    async def commit(self) -> None:
        pass

    async def rollback(self) -> None:
        pass
