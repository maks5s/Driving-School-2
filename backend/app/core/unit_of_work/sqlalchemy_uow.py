from sqlalchemy.ext.asyncio import AsyncSession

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
from .abstract_uow import AbstractUnitOfWork
from ..models import db_helper
from repositories.sqlalchemy import (
    SQLAlchemyUserRepository,
    SQLAlchemyStudentRepository,
    SQLAlchemyGroupRepository,
    SQLAlchemyCategoryTransmissionRepository,
    SQLAlchemyCabinetRepository,
    SQLAlchemyVehicleRepository,
    SQLAlchemyGroupScheduleRepository,
    SQLAlchemyPracticeScheduleRepository,
    SQLAlchemyTestingRepository,
)


class SQLAlchemyUnitOfWork(AbstractUnitOfWork):
    def __init__(self, session_factory=db_helper.get_session_factory()) -> None:
        self.session_factory = session_factory
        self.session: AsyncSession | None = None

    async def __aenter__(self) -> AbstractUnitOfWork:
        self.session = self.session_factory()

        self.users: AbstractUserRepository = SQLAlchemyUserRepository(self.session)
        self.students: AbstractStudentRepository = SQLAlchemyStudentRepository(self.session)
        self.groups: AbstractGroupRepository = SQLAlchemyGroupRepository(self.session)
        self.category_transmissions: AbstractCategoryTransmissionRepository = SQLAlchemyCategoryTransmissionRepository(
            self.session
        )
        self.cabinets: AbstractCabinetRepository = SQLAlchemyCabinetRepository(self.session)
        self.vehicles: AbstractVehicleRepository = SQLAlchemyVehicleRepository(self.session)
        self.group_schedules: AbstractGroupScheduleRepository = SQLAlchemyGroupScheduleRepository(self.session)
        self.practice_schedules: AbstractPracticeScheduleRepository = SQLAlchemyPracticeScheduleRepository(self.session)
        self.testing: AbstractTestingRepository = SQLAlchemyTestingRepository(self.session)

        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is not None:
                await self.rollback()
            else:
                try:
                    await self.commit()
                except Exception:
                    await self.rollback()
                    raise
        finally:
            await self.session.close()

    async def commit(self):
        if self.session:
            await self.session.commit()

    async def rollback(self):
        if self.session:
            await self.session.rollback()

    async def flush(self):
        if self.session:
            await self.session.flush()

    async def refresh(self, instance):
        if self.session:
            await self.session.refresh(instance)
