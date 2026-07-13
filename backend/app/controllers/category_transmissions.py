from typing import Literal

from fastapi import APIRouter, Depends, Query, status

from core.schemas.category import CategorySchema, CategoryCreateSchema, CategoryUpdateSchema, CategoriesPaginatedSchema
from core.schemas.category_transmission import (
    CategoryTransmissionSchema,
    CategoryTransmissionCreateSchema,
    CategoryTransmissionUpdateSchema,
    CategoryTransmissionsPaginatedSchema,
    CategoryTransmissionDetailsSchema,
)
from core.schemas.transmission import (
    TransmissionSchema,
    TransmissionCreateSchema,
    TransmissionUpdateSchema,
    TransmissionsPaginatedSchema,
)
from core.schemas.user import UserSchema
from dependencies import get_current_admin_user, get_current_admin_or_student_user
from services import CategoryTransmissionService

categories_router = APIRouter(prefix="/categories", tags=["Categories"])
transmissions_router = APIRouter(prefix="/transmissions", tags=["Transmissions"])
category_transmissions_router = APIRouter(prefix="/category-transmissions", tags=["Category Transmissions"])


# --- Categories ---

@categories_router.get("/all", response_model=list[CategorySchema])
async def get_all_categories(
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_or_student_user),
):
    return await service.get_all_categories()


@categories_router.get("/active", response_model=list[CategorySchema])
async def get_active_categories(
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_or_student_user),
):
    return await service.get_active_categories()


@categories_router.get("/", response_model=CategoriesPaginatedSchema)
async def get_categories_paginated(
    search: str | None = Query(None),
    sort_order: Literal["asc", "desc"] = Query("asc"),
    page_size: int = Query(10, ge=1, le=100),
    page_number: int = Query(1, ge=1),
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_categories_paginated(
        search=search,
        sort_order=sort_order,
        page_size=page_size,
        page_number=page_number,
    )


@categories_router.post("/", response_model=CategorySchema, status_code=status.HTTP_201_CREATED)
async def create_category(
    data: CategoryCreateSchema,
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.create_category(data)


@categories_router.put("/{category_id}", response_model=CategorySchema)
async def update_category(
    category_id: int,
    data: CategoryUpdateSchema,
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.update_category(category_id, data)


# --- Transmissions ---

@transmissions_router.get("/all", response_model=list[TransmissionSchema])
async def get_all_transmissions(
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_or_student_user),
):
    return await service.get_all_transmissions()


@transmissions_router.get("/active", response_model=list[TransmissionSchema])
async def get_active_transmissions(
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_or_student_user),
):
    return await service.get_active_transmissions()


@transmissions_router.get("/", response_model=TransmissionsPaginatedSchema)
async def get_transmissions_paginated(
    search: str | None = Query(None),
    sort_order: Literal["asc", "desc"] = Query("asc"),
    page_size: int = Query(10, ge=1, le=100),
    page_number: int = Query(1, ge=1),
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_transmissions_paginated(
        search=search,
        sort_order=sort_order,
        page_size=page_size,
        page_number=page_number,
    )


@transmissions_router.post("/", response_model=TransmissionSchema, status_code=status.HTTP_201_CREATED)
async def create_transmission(
    data: TransmissionCreateSchema,
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.create_transmission(data)


@transmissions_router.put("/{transmission_id}", response_model=TransmissionSchema)
async def update_transmission(
    transmission_id: int,
    data: TransmissionUpdateSchema,
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.update_transmission(transmission_id, data)


# --- Category Transmissions ---

@category_transmissions_router.get("/all", response_model=list[CategoryTransmissionSchema])
async def get_all_category_transmissions(
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_or_student_user),
):
    return await service.get_all_category_transmissions()


@category_transmissions_router.get("/active", response_model=list[CategoryTransmissionSchema])
async def get_active_category_transmissions(
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_or_student_user),
):
    return await service.get_all_active_category_transmissions()


@category_transmissions_router.get("/", response_model=CategoryTransmissionsPaginatedSchema)
async def get_category_transmissions_paginated(
    search: str | None = Query(None),
    is_active: bool | None = Query(None),
    sort_order: Literal["asc", "desc"] = Query("asc"),
    page_size: int = Query(10, ge=1, le=100),
    page_number: int = Query(1, ge=1),
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_category_transmissions_paginated(
        search=search,
        is_active=is_active,
        sort_order=sort_order,
        page_size=page_size,
        page_number=page_number,
    )


@category_transmissions_router.get(
    "/categories/{category_id}/transmissions/{transmission_id}",
    response_model=CategoryTransmissionDetailsSchema,
)
async def get_category_transmission_details(
    category_id: int,
    transmission_id: int,
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.get_category_transmission_details(category_id, transmission_id)


@category_transmissions_router.post(
    "/",
    response_model=CategoryTransmissionSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_category_transmission(
    data: CategoryTransmissionCreateSchema,
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.create_category_transmission(data)


@category_transmissions_router.put(
    "/categories/{category_id}/transmissions/{transmission_id}",
    response_model=CategoryTransmissionSchema,
)
async def update_category_transmission(
    category_id: int,
    transmission_id: int,
    data: CategoryTransmissionUpdateSchema,
    service: CategoryTransmissionService = Depends(),
    _: UserSchema = Depends(get_current_admin_user),
):
    return await service.update_category_transmission(category_id, transmission_id, data)
