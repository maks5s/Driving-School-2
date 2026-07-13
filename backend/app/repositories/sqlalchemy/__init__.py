from .user import SQLAlchemyUserRepository
from .student import SQLAlchemyStudentRepository
from .group import SQLAlchemyGroupRepository
from .category_transmission import SQLAlchemyCategoryTransmissionRepository
from .cabinet import SQLAlchemyCabinetRepository
from .vehicle import SQLAlchemyVehicleRepository
from .group_schedule import SQLAlchemyGroupScheduleRepository
from .practice_schedule import SQLAlchemyPracticeScheduleRepository
from .testing import SQLAlchemyTestingRepository

__all__ = (
    "SQLAlchemyUserRepository",
    "SQLAlchemyStudentRepository",
    "SQLAlchemyGroupRepository",
    "SQLAlchemyCategoryTransmissionRepository",
    "SQLAlchemyCabinetRepository",
    "SQLAlchemyVehicleRepository",
    "SQLAlchemyGroupScheduleRepository",
    "SQLAlchemyPracticeScheduleRepository",
    "SQLAlchemyTestingRepository",
)
