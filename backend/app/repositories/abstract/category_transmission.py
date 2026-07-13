from abc import ABC, abstractmethod

from core.schemas.category import CategorySchema, CategoryCreateSchema, CategoryUpdateSchema, CategoryPaginatedReadSchema
from core.schemas.transmission import TransmissionSchema, TransmissionCreateSchema, TransmissionUpdateSchema, TransmissionPaginatedReadSchema
from core.schemas.category_transmission import (
    CategoryTransmissionSchema,
    CategoryTransmissionCreateInternalSchema,
    CategoryTransmissionUpdateSchema,
    CategoryTransmissionPaginatedReadSchema,
    CategoryTransmissionDetailsSchema,
)
from core.schemas.instructor_category_transmission import (
    InstructorCategoryTransmissionSchema,
    InstructorCategoryTransmissionCreateSchema,
)


class AbstractCategoryTransmissionRepository(ABC):
    # --- Category ---
    @abstractmethod
    async def get_category_by_id(self, category_id: int) -> CategorySchema | None: ...

    @abstractmethod
    async def get_category_by_name(self, name: str) -> CategorySchema | None: ...

    @abstractmethod
    async def get_all_categories(self) -> list[CategorySchema]: ...

    @abstractmethod
    async def get_active_categories(self) -> list[CategorySchema]: ...

    @abstractmethod
    async def create_category(self, data: CategoryCreateSchema) -> CategorySchema: ...

    @abstractmethod
    async def update_category(self, category_id: int, data: CategoryUpdateSchema) -> CategorySchema | None: ...

    # --- Transmission ---
    @abstractmethod
    async def get_transmission_by_id(self, transmission_id: int) -> TransmissionSchema | None: ...

    @abstractmethod
    async def get_transmission_by_name(self, name: str) -> TransmissionSchema | None: ...

    @abstractmethod
    async def get_all_transmissions(self) -> list[TransmissionSchema]: ...

    @abstractmethod
    async def get_active_transmissions(self) -> list[TransmissionSchema]: ...

    @abstractmethod
    async def create_transmission(self, data: TransmissionCreateSchema) -> TransmissionSchema: ...

    @abstractmethod
    async def update_transmission(
        self,
        transmission_id: int,
        data: TransmissionUpdateSchema
    ) -> TransmissionSchema | None: ...

    # --- CategoryTransmission ---
    @abstractmethod
    async def get_by_ids(self, category_id: int, transmission_id: int) -> CategoryTransmissionSchema | None: ...

    @abstractmethod
    async def get_all_by_category(self, category_id: int) -> list[CategoryTransmissionSchema]: ...

    @abstractmethod
    async def get_all_active(self) -> list[CategoryTransmissionSchema]: ...

    @abstractmethod
    async def get_all(self) -> list[CategoryTransmissionSchema]: ...

    @abstractmethod
    async def create(self, data: CategoryTransmissionCreateInternalSchema) -> CategoryTransmissionSchema: ...

    @abstractmethod
    async def update(
        self,
        category_id: int,
        transmission_id: int,
        data: CategoryTransmissionUpdateSchema
    ) -> CategoryTransmissionSchema | None: ...

    # --- InstructorCategoryTransmission ---
    @abstractmethod
    async def get_instructor_qualification(
        self, instructor_id: int, category_id: int, transmission_id: int
    ) -> InstructorCategoryTransmissionSchema | None: ...

    @abstractmethod
    async def get_instructor_qualifications(
        self, instructor_id: int
    ) -> list[InstructorCategoryTransmissionSchema]: ...

    @abstractmethod
    async def create_instructor_qualification(
        self, data: InstructorCategoryTransmissionCreateSchema
    ) -> InstructorCategoryTransmissionSchema: ...

    @abstractmethod
    async def delete_instructor_qualification(
        self, instructor_id: int, category_id: int, transmission_id: int
    ) -> bool: ...

    # --- Paginated ---
    @abstractmethod
    async def get_categories_paginated(
        self,
        search: str | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[CategoryPaginatedReadSchema], int]: ...

    @abstractmethod
    async def get_transmissions_paginated(
        self,
        search: str | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[TransmissionPaginatedReadSchema], int]: ...

    @abstractmethod
    async def get_category_transmissions_paginated(
        self,
        search: str | None,
        is_active: bool | None,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[CategoryTransmissionPaginatedReadSchema], int]: ...

    @abstractmethod
    async def get_category_transmission_details(
        self, category_id: int, transmission_id: int
    ) -> CategoryTransmissionDetailsSchema | None: ...
