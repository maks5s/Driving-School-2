from typing import Literal

from fastapi import APIRouter, Depends, Query, status

from core.enums import GroupStudyStatus
from core.schemas.group import GroupSchema, GroupCreateSchema, GroupUpdateSchema, GroupsPaginatedSchema, GroupDetailsSchema
from core.schemas.user import UserSchema
from dependencies import get_current_admin_user
from services import GroupService

router = APIRouter(prefix="/groups", tags=["Groups"])


@router.get("/all", response_model=list[GroupSchema])
async def get_all_groups(
    service: GroupService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_all_groups()


@router.get("/", response_model=GroupsPaginatedSchema)
async def get_groups_paginated(
    search: str | None = Query(None),
    category_id: int | None = Query(None),
    study_status: GroupStudyStatus | None = Query(None),
    only_without_schedule: bool = Query(False),
    sort_order: Literal["asc", "desc"] = Query("asc"),
    page_size: int = Query(10, ge=1, le=100),
    page_number: int = Query(1, ge=1),
    service: GroupService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_groups_paginated(
        search=search,
        category_id=category_id,
        study_status=study_status,
        only_without_schedule=only_without_schedule,
        sort_order=sort_order,
        page_size=page_size,
        page_number=page_number,
    )


@router.get("/created/categories/{category_id}/transmissions/{transmission_id}", response_model=list[GroupSchema])
async def get_created_groups_by_category_and_transmission(
    category_id: int,
    transmission_id: int,
    service: GroupService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
        return await service.get_created_groups_by_category_and_transmission(
        category_id=category_id,
        transmission_id=transmission_id,
    )


@router.get("/{group_id}", response_model=GroupDetailsSchema)
async def get_group_details(
    group_id: int,
    service: GroupService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_group_details(group_id)


@router.post("/", response_model=GroupSchema, status_code=status.HTTP_201_CREATED)
async def create_group(
    data: GroupCreateSchema,
    service: GroupService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.create_group(data)


@router.put("/{group_id}", response_model=GroupSchema)
async def update_group(
    group_id: int,
    data: GroupUpdateSchema,
    service: GroupService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.update_group(group_id, data)
