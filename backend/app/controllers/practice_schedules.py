from fastapi import APIRouter, Depends, status

from core.schemas.practice_schedule import (
    GeneratePracticeScheduleSchema,
    PracticeTimeSlotSchema,
    PracticeTimeSlotScheduleViewSchema,
    GetPracticeScheduleParametersSchema,
    FreePracticeScheduleParametersSchema,
    PracticeScheduleSchema,
    PracticeScheduleUpdateSchema, PracticeScheduleInstructorUpdateSchema,
)
from core.schemas.user import UserSchema
from dependencies import get_current_admin_user, get_current_instructor_user, get_current_admin_or_instructor_user
from services import PracticeScheduleService, VehicleService, StudentService

practice_schedules_router = APIRouter(prefix="/practice-schedules", tags=["Practice Schedules"])
study_plans_router = APIRouter(prefix="/study-plans", tags=["Practice Schedules"])


@practice_schedules_router.post(
    "/generate",
    response_model=list[PracticeTimeSlotScheduleViewSchema],
    status_code=status.HTTP_200_OK,
)
async def generate_practice_schedule(
    data: GeneratePracticeScheduleSchema,
    service: PracticeScheduleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.generate_practice_schedule(data)


@practice_schedules_router.put("/{schedule_id}/admin", response_model=PracticeScheduleSchema)
async def update_practice_schedule_admin(
    schedule_id: int,
    data: PracticeScheduleUpdateSchema,
    service: PracticeScheduleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.update_schedule(schedule_id, data)


@practice_schedules_router.put("/{schedule_id}/instructor", response_model=PracticeScheduleSchema)
async def update_practice_schedule_instructor(
    schedule_id: int,
    data: PracticeScheduleInstructorUpdateSchema,
    service: PracticeScheduleService = Depends(),
    _: UserSchema = Depends(get_current_instructor_user),
):
    practice_schedule = await service.get_schedule_by_id(schedule_id)

    return await service.update_schedule(
        schedule_id,
        PracticeScheduleUpdateSchema(
            **data.model_dump(),
            vehicle_id=practice_schedule.vehicle_id,
            instructor_id=practice_schedule.instructor_id
        )
    )


@study_plans_router.post(
    "/{study_plan_id}/practice-schedule/confirm",
    response_model=list[PracticeScheduleSchema],
    status_code=status.HTTP_201_CREATED,
)
async def confirm_practice_schedule(
    study_plan_id: int,
    data: list[PracticeTimeSlotSchema],
    service: PracticeScheduleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.confirm_practice_schedule(study_plan_id, data)


@study_plans_router.post(
    "/{study_plan_id}/practice-schedule/parameters",
    response_model=FreePracticeScheduleParametersSchema,
)
async def get_free_parameters_via_confirm(
    study_plan_id: int,
    data: GetPracticeScheduleParametersSchema,
    service: PracticeScheduleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_free_schedule_parameters(study_plan_id, data)


@practice_schedules_router.post(
    "/{schedule_id}/parameters",
    response_model=FreePracticeScheduleParametersSchema,
)
async def get_free_parameters_via_edit(
    schedule_id: int,
    data: GetPracticeScheduleParametersSchema,
    practice_schedule_service: PracticeScheduleService = Depends(),
    vehicle_service: VehicleService = Depends(),
    student_service: StudentService = Depends(),
    _: UserSchema = Depends(get_current_admin_or_instructor_user),
):
    practice_schedule = await practice_schedule_service.get_schedule_by_id(schedule_id)

    vehicle = await vehicle_service.get_vehicle_by_id(practice_schedule.vehicle_id)

    study_plan = await student_service.get_plan_by_student_category_transmission(
        practice_schedule.student_id,
        vehicle.category_id,
        vehicle.transmission_id
    )

    return await practice_schedule_service.get_free_schedule_parameters(study_plan.id, data, practice_schedule.id)
