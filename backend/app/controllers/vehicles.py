from typing import Literal

from fastapi import APIRouter, Depends, Query, status

from core.schemas.user import UserSchema
from core.schemas.vehicle import VehicleSchema, VehicleCreateSchema, VehicleUpdateSchema, VehiclesPaginatedSchema
from dependencies import get_current_admin_user
from services import VehicleService

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])


@router.get("/all", response_model=list[VehicleSchema])
async def get_all_vehicles(
    service: VehicleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_all_vehicles()


@router.get("/", response_model=VehiclesPaginatedSchema)
async def get_vehicles_paginated(
    search: str | None = Query(None),
    category_id: int | None = Query(None),
    transmission_id: int | None = Query(None),
    is_active: bool | None = Query(None),
    sort_by: Literal["brand", "model", "license_plate"] = Query("license_plate"),
    sort_order: Literal["asc", "desc"] = Query("asc"),
    page_size: int = Query(10, ge=1, le=100),
    page_number: int = Query(1, ge=1),
    service: VehicleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_vehicles_paginated(
        search=search,
        category_id=category_id,
        transmission_id=transmission_id,
        is_active=is_active,
        sort_by=sort_by,
        sort_order=sort_order,
        page_size=page_size,
        page_number=page_number,
    )


@router.post("/", response_model=VehicleSchema, status_code=status.HTTP_201_CREATED)
async def create_vehicle(
    data: VehicleCreateSchema,
    service: VehicleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.create_vehicle(data)


@router.put("/{vehicle_id}", response_model=VehicleSchema)
async def update_vehicle(
    vehicle_id: int,
    data: VehicleUpdateSchema,
    service: VehicleService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.update_vehicle(vehicle_id, data)
