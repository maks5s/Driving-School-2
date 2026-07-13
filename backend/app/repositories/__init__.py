from .abstract import (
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
from .sqlalchemy import (
    SQLAlchemyUserRepository,
    SQLAlchemyGroupRepository,
    SQLAlchemyCategoryTransmissionRepository,
    SQLAlchemyCabinetRepository,
    SQLAlchemyVehicleRepository,
    SQLAlchemyGroupScheduleRepository,
    SQLAlchemyPracticeScheduleRepository,
    SQLAlchemyTestingRepository,
)
