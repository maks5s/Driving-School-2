from typing import Literal

from fastapi import APIRouter, Depends, Query, status

from core.schemas.cabinet import CabinetSchema, CabinetCreateSchema, CabinetUpdateSchema, CabinetsPaginatedSchema
from core.schemas.user import UserSchema
from dependencies import get_current_admin_user
from services import CabinetService

router = APIRouter(prefix="/cabinets", tags=["Cabinets"])


@router.get("/all", response_model=list[CabinetSchema])
async def get_all_cabinets(
    service: CabinetService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_all_cabinets()


@router.get("/", response_model=CabinetsPaginatedSchema)
async def get_cabinets_paginated(
    search: str | None = Query(None),
    is_active: bool | None = Query(None),
    sort_order: Literal["asc", "desc"] = Query("asc"),
    page_size: int = Query(10, ge=1, le=100),
    page_number: int = Query(1, ge=1),
    service: CabinetService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_cabinets_paginated(
        search=search,
        is_active=is_active,
        sort_order=sort_order,
        page_size=page_size,
        page_number=page_number,
    )


@router.post("/", response_model=CabinetSchema, status_code=status.HTTP_201_CREATED)
async def create_cabinet(
    data: CabinetCreateSchema,
    service: CabinetService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.create_cabinet(data)


@router.put("/{cabinet_id}", response_model=CabinetSchema)
async def update_cabinet(
    cabinet_id: int,
    data: CabinetUpdateSchema,
    service: CabinetService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.update_cabinet(cabinet_id, data)
