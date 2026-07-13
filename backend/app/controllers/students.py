from typing import Literal

from fastapi import APIRouter, Depends, Query, BackgroundTasks

from core.enums import StudyRequestStatus
from core.schemas.student import StudentsPaginatedSchema, StudentDetailsSchema
from core.schemas.study_plan import StudyPlanSchema, StudyPlanUpdateSchema
from core.schemas.study_request import (
    StudyRequestCreateSchema,
    StudyRequestUpdateSchema,
    StudyRequestSchema,
    StudyRequestsPaginatedSchema,
    UpdateRequestBody,
)
from core.schemas.user import UserSchema, UserReadSchema
from dependencies import get_current_admin_user, get_current_student_user, get_current_admin_or_student_user
from services import StudentService

router = APIRouter(prefix="/students", tags=["Students"])


@router.get("/all", response_model=list[UserReadSchema])
async def get_all_students(
    service: StudentService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_all_students()


@router.get("/requests", response_model=StudyRequestsPaginatedSchema)
async def get_requests_paginated(
    request_status: StudyRequestStatus | None = Query(None),
    page_size: int = Query(10, ge=1, le=100),
    page_number: int = Query(1, ge=1),
    service: StudentService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_requests_paginated(
        request_status=request_status,
        page_size=page_size,
        page_number=page_number,
    )


@router.post("/requests", response_model=StudyRequestSchema, status_code=201)
async def create_request(
    data: StudyRequestCreateSchema,
    service: StudentService = Depends(),
    _: UserSchema = Depends(get_current_student_user),
):
    return await service.create_request(data)


@router.patch("/requests/{request_id}", response_model=StudyRequestSchema)
async def update_request(
    request_id: int,
    body: UpdateRequestBody,
    background_tasks: BackgroundTasks,
    service: StudentService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.update_request(
        request_id,
        StudyRequestUpdateSchema(request_status=body.request_status),
        background_tasks,
        body.group_id,
    )


@router.patch("/plans/{plan_id}", response_model=StudyPlanSchema)
async def update_plan(
    plan_id: int,
    data: StudyPlanUpdateSchema,
    service: StudentService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.update_plan(plan_id, data)


@router.get("/", response_model=StudentsPaginatedSchema)
async def get_students_paginated(
    search: str | None = Query(None),
    category_id: int | None = Query(None),
    transmission_id: int | None = Query(None),
    is_studying: bool | None = Query(None),
    only_without_schedule: bool = Query(False),
    sort_by: Literal["email", "last_name", "first_name"] = Query("email"),
    sort_order: Literal["asc", "desc"] = Query("asc"),
    page_size: int = Query(10, ge=1, le=100),
    page_number: int = Query(1, ge=1),
    service: StudentService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_students_paginated(
        search=search,
        category_id=category_id,
        transmission_id=transmission_id,
        is_studying=is_studying,
        only_without_schedule=only_without_schedule,
        sort_by=sort_by,
        sort_order=sort_order,
        page_size=page_size,
        page_number=page_number,
    )


@router.get("/{student_id}/requests", response_model=list[StudyRequestSchema])
async def get_requests_by_student(
    student_id: int,
    service: StudentService = Depends(),
    _: UserSchema = Depends(get_current_student_user),
):
    return await service.get_requests_by_student(student_id)


@router.get("/{student_id}", response_model=StudentDetailsSchema)
async def get_student_details(
    student_id: int,
    service: StudentService = Depends(),
    _: UserSchema = Depends(get_current_admin_or_student_user),
):
    return await service.get_student_details(student_id)
