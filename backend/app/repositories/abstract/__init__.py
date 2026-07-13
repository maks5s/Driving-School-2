from .user import AbstractUserRepository
from .student import AbstractStudentRepository
from .group import AbstractGroupRepository
from .category_transmission import AbstractCategoryTransmissionRepository
from .cabinet import AbstractCabinetRepository
from .vehicle import AbstractVehicleRepository
from .group_schedule import AbstractGroupScheduleRepository
from .practice_schedule import AbstractPracticeScheduleRepository
from .testing import AbstractTestingRepository

__all__ = (
    "AbstractUserRepository",
    "AbstractStudentRepository",
    "AbstractGroupRepository",
    "AbstractCategoryTransmissionRepository",
    "AbstractCabinetRepository",
    "AbstractVehicleRepository",
    "AbstractGroupScheduleRepository",
    "AbstractPracticeScheduleRepository",
    "AbstractTestingRepository",
)
