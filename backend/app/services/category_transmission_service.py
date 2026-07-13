from fastapi import Depends, HTTPException, status

from core.unit_of_work.abstract_uow import AbstractUnitOfWork
from core.schemas.category import CategorySchema, CategoryCreateSchema, CategoryUpdateSchema, CategoriesPaginatedSchema
from core.schemas.transmission import (
    TransmissionSchema,
    TransmissionCreateSchema,
    TransmissionUpdateSchema,
    TransmissionsPaginatedSchema,
)
from core.schemas.category_transmission import (
    CategoryTransmissionSchema,
    CategoryTransmissionCreateInternalSchema,
    CategoryTransmissionUpdateSchema,
    CategoryTransmissionCreateSchema,
    CategoryTransmissionsPaginatedSchema,
    CategoryTransmissionDetailsSchema,
)
from dependencies import get_uow


class CategoryTransmissionService:
    def __init__(self, uow: AbstractUnitOfWork = Depends(get_uow)):
        self.uow = uow

    # --- Category ---

    async def get_categories_paginated(
        self,
        search: str | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> CategoriesPaginatedSchema:
        async with self.uow as uow:
            categories, total = await uow.category_transmissions.get_categories_paginated(
                search=search,
                sort_order=sort_order,
                page_size=page_size,
                page_number=page_number,
            )
            return CategoriesPaginatedSchema(categories=categories, total_categories=total)

    async def get_all_categories(self) -> list[CategorySchema]:
        async with self.uow as uow:
            return await uow.category_transmissions.get_all_categories()

    async def get_active_categories(self) -> list[CategorySchema]:
        async with self.uow as uow:
            return await uow.category_transmissions.get_active_categories()

    async def create_category(self, data: CategoryCreateSchema) -> CategorySchema:
        async with self.uow as uow:
            existing = await uow.category_transmissions.get_category_by_name(data.name.lower())
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Категорія з такою назвою вже існує",
                )
            return await uow.category_transmissions.create_category(data)

    async def update_category(
        self, category_id: int, data: CategoryUpdateSchema
    ) -> CategorySchema:
        async with self.uow as uow:
            category = await uow.category_transmissions.get_category_by_id(category_id)
            if not category:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Категорію не знайдено"
                )
            if data.name.lower() != category.name.lower():
                existing = await uow.category_transmissions.get_category_by_name(data.name.lower())
                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Назва категорії вже зайнята",
                    )
            return await uow.category_transmissions.update_category(category_id, data)

    # --- Transmission ---

    async def get_transmissions_paginated(
        self,
        search: str | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> TransmissionsPaginatedSchema:
        async with self.uow as uow:
            transmissions, total = await uow.category_transmissions.get_transmissions_paginated(
                search=search,
                sort_order=sort_order,
                page_size=page_size,
                page_number=page_number,
            )
            return TransmissionsPaginatedSchema(transmissions=transmissions, total_transmissions=total)

    async def get_all_transmissions(self) -> list[TransmissionSchema]:
        async with self.uow as uow:
            return await uow.category_transmissions.get_all_transmissions()

    async def get_active_transmissions(self) -> list[TransmissionSchema]:
        async with self.uow as uow:
            return await uow.category_transmissions.get_active_transmissions()

    async def create_transmission(self, data: TransmissionCreateSchema) -> TransmissionSchema:
        async with self.uow as uow:
            existing = await uow.category_transmissions.get_transmission_by_name(data.name.lower())
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Тип трансмісії з такою назвою вже існує",
                )
            return await uow.category_transmissions.create_transmission(data)

    async def update_transmission(
        self, transmission_id: int, data: TransmissionUpdateSchema
    ) -> TransmissionSchema:
        async with self.uow as uow:
            transmission = await uow.category_transmissions.get_transmission_by_id(
                transmission_id
            )
            if not transmission:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Тип трансмісії не знайдено"
                )
            if data.name.lower() != transmission.name.lower():
                existing = await uow.category_transmissions.get_transmission_by_name(data.name.lower())
                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Назва типу трансмісії вже зайнята",
                    )
            return await uow.category_transmissions.update_transmission(transmission_id, data)

    # --- CategoryTransmission ---

    async def get_category_transmissions_paginated(
        self,
        search: str | None,
        is_active: bool | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> CategoryTransmissionsPaginatedSchema:
        async with self.uow as uow:
            items, total = await uow.category_transmissions.get_category_transmissions_paginated(
                search=search,
                is_active=is_active,
                sort_order=sort_order,
                page_size=page_size,
                page_number=page_number,
            )
            return CategoryTransmissionsPaginatedSchema(
                category_transmissions=items,
                total_category_transmissions=total,
            )

    async def get_category_transmission_details(
        self, category_id: int, transmission_id: int
    ) -> CategoryTransmissionDetailsSchema:
        async with self.uow as uow:
            result = await uow.category_transmissions.get_category_transmission_details(
                category_id, transmission_id
            )
            if not result:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Комбінацію категорія-трансмісія не знайдено",
                )
            return result

    async def get_all_category_transmissions(self) -> list[CategoryTransmissionSchema]:
        async with self.uow as uow:
            return await uow.category_transmissions.get_all()

    async def get_all_active_category_transmissions(self) -> list[CategoryTransmissionSchema]:
        async with self.uow as uow:
            return await uow.category_transmissions.get_all_active()

    async def create_category_transmission(
        self, data: CategoryTransmissionCreateSchema
    ) -> CategoryTransmissionSchema:
        async with self.uow as uow:
            category = await uow.category_transmissions.get_category_by_id(data.category_id)
            if not category:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Категорію не знайдено"
                )
            transmission = await uow.category_transmissions.get_transmission_by_id(
                data.transmission_id
            )
            if not transmission:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Тип трансмісії не знайдено"
                )
            existing = await uow.category_transmissions.get_by_ids(
                data.category_id, data.transmission_id
            )
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Комбінація категорія-трансмісія вже існує",
                )
            category_transmission_data = CategoryTransmissionCreateInternalSchema(
                practice_lessons_amount=data.practice_lessons_amount,
                practice_lesson_duration=data.practice_lesson_duration,
                description=data.description,
                category_id=data.category_id,
                transmission_id=data.transmission_id,
                is_active=True
            )
            return await uow.category_transmissions.create(category_transmission_data)

    async def update_category_transmission(
        self,
        category_id: int,
        transmission_id: int,
        data: CategoryTransmissionUpdateSchema,
    ) -> CategoryTransmissionSchema:
        async with self.uow as uow:
            ct = await uow.category_transmissions.get_by_ids(category_id, transmission_id)
            if not ct:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Комбінацію категорія-трансмісія не знайдено",
                )
            return await uow.category_transmissions.update(category_id, transmission_id, data)

