from fastapi import APIRouter, Depends, status

from core.schemas.group_schedule import (
    GenerateGroupScheduleSchema,
    GroupTimeSlotSchema,
    GroupTimeSlotScheduleViewSchema,
    GroupScheduleUpdateSchema,
    GroupScheduleSchema,
    GetGroupScheduleParametersSchema,
    FreeGroupScheduleParametersSchema, GroupScheduleInstructorUpdateSchema,
)
from core.schemas.user import UserSchema
from dependencies import get_current_admin_user, get_current_instructor_user, get_current_admin_or_instructor_user
from services import GroupScheduleService, GroupService

group_schedules_router = APIRouter(prefix="/group-schedules", tags=["Group Schedules"])
groups_schedule_router = APIRouter(prefix="/groups", tags=["Group Schedules"])


@group_schedules_router.post(
    "/generate",
    response_model=list[GroupTimeSlotScheduleViewSchema],
    status_code=status.HTTP_200_OK,
)
async def generate_group_schedule(
    data: GenerateGroupScheduleSchema,
    service: GroupScheduleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.generate_group_schedule(data)


@group_schedules_router.put("/{schedule_id}/admin", response_model=GroupScheduleSchema)
async def update_group_schedule_admin(
    schedule_id: int,
    data: GroupScheduleUpdateSchema,
    service: GroupScheduleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.update_schedule(schedule_id, data)


@group_schedules_router.put("/{schedule_id}/instructor", response_model=GroupScheduleSchema)
async def update_group_schedule_instructor(
    schedule_id: int,
    data: GroupScheduleInstructorUpdateSchema,
    service: GroupScheduleService = Depends(),
    _: UserSchema = Depends(get_current_instructor_user),
):
    group_schedule = await service.get_schedule_by_id(schedule_id)

    return await service.update_schedule(
        schedule_id,
        GroupScheduleUpdateSchema(
            **data.model_dump(),
            cabinet_id=group_schedule.cabinet_id,
            instructor_id=group_schedule.instructor_id
        )
    )


@groups_schedule_router.post(
    "/{group_id}/schedule/confirm",
    response_model=list[GroupScheduleSchema],
    status_code=status.HTTP_201_CREATED,
)
async def confirm_group_schedule(
    group_id: int,
    data: list[GroupTimeSlotSchema],
    service: GroupScheduleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.confirm_group_schedule(group_id, data)


@groups_schedule_router.post(
    "/{group_id}/schedule/parameters",
    response_model=FreeGroupScheduleParametersSchema,
)
async def get_free_parameters_via_confirm(
    group_id: int,
    data: GetGroupScheduleParametersSchema,
    service: GroupScheduleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_free_schedule_parameters(group_id, data)


@group_schedules_router.post(
    "/{schedule_id}/parameters",
    response_model=FreeGroupScheduleParametersSchema,
)
async def get_free_parameters_via_edit(
    schedule_id: int,
    data: GetGroupScheduleParametersSchema,
    group_service: GroupService = Depends(),
    group_schedule_service: GroupScheduleService = Depends(),
    _: UserSchema = Depends(get_current_admin_or_instructor_user),
):
    group_schedule = await group_schedule_service.get_schedule_by_id(schedule_id)

    group = await group_service.get_group_by_id(group_schedule.group_id)

    return await group_schedule_service.get_free_schedule_parameters(group.id, data, group_schedule.id)
