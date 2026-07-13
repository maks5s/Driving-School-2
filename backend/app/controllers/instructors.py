from typing import Literal

from fastapi import APIRouter, Depends, Query, status

from core.schemas.instructor import InstructorsPaginatedSchema, InstructorDetailsSchema
from core.schemas.instructor_category_transmission import InstructorCategoryTransmissionSchema, AddQualificationBody
from core.schemas.user import UserSchema, UserReadSchema
from dependencies import get_current_admin_user
from services import InstructorService

router = APIRouter(prefix="/instructors", tags=["Instructors"])


@router.get("/all", response_model=list[UserReadSchema])
async def get_all_instructors(
    service: InstructorService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_all_instructors()


@router.get("/", response_model=InstructorsPaginatedSchema)
async def get_instructors_paginated(
    search: str | None = Query(None),
    category_id: int | None = Query(None),
    transmission_id: int | None = Query(None),
    sort_by: Literal["email", "last_name", "first_name"] = Query("email"),
    sort_order: Literal["asc", "desc"] = Query("asc"),
    page_size: int = Query(10, ge=1, le=100),
    page_number: int = Query(1, ge=1),
    service: InstructorService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_instructors_paginated(
        search=search,
        category_id=category_id,
        transmission_id=transmission_id,
        sort_by=sort_by,
        sort_order=sort_order,
        page_size=page_size,
        page_number=page_number,
    )


@router.get(
    "/by-qualification/categories/{category_id}",
    response_model=list[UserReadSchema]
)
async def get_instructors_by_category(
    category_id: int,
    service: InstructorService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_instructors_by_category(category_id)


@router.get(
    "/by-qualification/categories/{category_id}/transmissions/{transmission_id}",
    response_model=list[UserReadSchema]
)
async def get_instructors_by_qualification(
    category_id: int,
    transmission_id: int,
    service: InstructorService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_instructors_by_qualification(category_id, transmission_id)


@router.get("/{instructor_id}", response_model=InstructorDetailsSchema)
async def get_instructor_details(
    instructor_id: int,
    service: InstructorService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_instructor_details(instructor_id)


@router.post(
    "/{instructor_id}/qualifications",
    response_model=InstructorCategoryTransmissionSchema,
    status_code=status.HTTP_201_CREATED,
)
async def add_qualification(
    instructor_id: int,
    body: AddQualificationBody,
    service: InstructorService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.add_qualification(instructor_id, body.category_id, body.transmission_id)


@router.delete(
    "/{instructor_id}/qualifications/{category_id}/{transmission_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def remove_qualification(
    instructor_id: int,
    category_id: int,
    transmission_id: int,
    service: InstructorService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    await service.remove_qualification(instructor_id, category_id, transmission_id)
