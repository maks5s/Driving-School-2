from fastapi import APIRouter

from core.config import settings
from controllers.auth import router as auth_router
from controllers.cabinets import router as cabinets_router
from controllers.category_transmissions import (
    categories_router,
    category_transmissions_router,
    transmissions_router,
)
from controllers.group_schedules import group_schedules_router, groups_schedule_router
from controllers.groups import router as groups_router
from controllers.instructors import router as instructors_router
from controllers.practice_schedules import practice_schedules_router, study_plans_router
from controllers.schedule import router as schedule_router
from controllers.students import router as students_router
from controllers.testing import router as testing_router
from controllers.users import router as users_router
from controllers.vehicles import router as vehicles_router

router = APIRouter(prefix=settings.api.prefix)

router.include_router(auth_router)
router.include_router(users_router)
router.include_router(students_router)
router.include_router(instructors_router)
router.include_router(groups_router)
router.include_router(groups_schedule_router)
router.include_router(categories_router)
router.include_router(transmissions_router)
router.include_router(category_transmissions_router)
router.include_router(cabinets_router)
router.include_router(vehicles_router)
router.include_router(group_schedules_router)
router.include_router(practice_schedules_router)
router.include_router(study_plans_router)
router.include_router(schedule_router)
router.include_router(testing_router)
