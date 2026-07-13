from .user_service import UserService
from .auth_service import AuthService
from .student_service import StudentService
from .instructor_service import InstructorService
from .group_service import GroupService
from .category_transmission_service import CategoryTransmissionService
from .cabinet_service import CabinetService
from .vehicle_service import VehicleService
from .group_schedule_service import GroupScheduleService
from .practice_schedule_service import PracticeScheduleService
from .testing_service import TestingService

__all__ = (
    "UserService",
    "AuthService",
    "StudentService",
    "InstructorService",
    "GroupService",
    "CategoryTransmissionService",
    "CabinetService",
    "VehicleService",
    "GroupScheduleService",
    "PracticeScheduleService",
    "TestingService",
)
