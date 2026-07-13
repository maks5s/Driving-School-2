from abc import ABC, abstractmethod

from core.schemas.user import (
    UserSchema,
    UserCreateInternalSchema,
    UserUpdateInternalSchema,
)
from core.schemas.role import RoleSchema
from core.schemas.email_verification import (
    EmailVerificationSchema,
    EmailVerificationCreateSchema,
)
from core.schemas.instructor import InstructorPaginatedReadSchema, InstructorDetailsSchema


class AbstractUserRepository(ABC):
    # --- User ---
    @abstractmethod
    async def get_by_id(self, user_id: int) -> UserSchema | None: ...

    @abstractmethod
    async def get_by_email(self, email: str) -> UserSchema | None: ...

    @abstractmethod
    async def get_all_by_role_id(self, role_id: int) -> list[UserSchema]: ...

    @abstractmethod
    async def get_all_active_by_role_id(self, role_id: int) -> list[UserSchema]: ...

    @abstractmethod
    async def get_all_verified_by_role_id(self, role_id: int) -> list[UserSchema]: ...

    @abstractmethod
    async def create(self, data: UserCreateInternalSchema) -> UserSchema: ...

    @abstractmethod
    async def update(self, user_id: int, data: UserUpdateInternalSchema) -> UserSchema | None: ...

    # --- Role ---
    @abstractmethod
    async def get_role_by_id(self, role_id: int) -> RoleSchema | None: ...

    @abstractmethod
    async def get_role_by_name(self, name: str) -> RoleSchema | None: ...

    # --- EmailVerification ---
    @abstractmethod
    async def get_verification_by_id(self, verification_id: int) -> EmailVerificationSchema | None: ...

    @abstractmethod
    async def get_verification_by_token(self, token: str) -> EmailVerificationSchema | None: ...

    @abstractmethod
    async def get_last_verification_by_user(self, user_id: int) -> EmailVerificationSchema: ...

    @abstractmethod
    async def create_verification(self, data: EmailVerificationCreateSchema) -> EmailVerificationSchema: ...

    @abstractmethod
    async def delete_verification(self, verification_id: int) -> bool: ...

    @abstractmethod
    async def delete_verifications_by_user(self, user_id: int) -> None: ...

    # --- Instructor Paginated ---
    @abstractmethod
    async def get_instructors_paginated(
        self,
        instructor_role_id: int,
        search: str | None,
        category_id: int | None,
        transmission_id: int | None,
        sort_by: str,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[InstructorPaginatedReadSchema], int]: ...

    @abstractmethod
    async def get_instructor_with_qualifications(
        self, instructor_id: int
    ) -> InstructorDetailsSchema | None: ...

    @abstractmethod
    async def get_instructors_by_qualification(
        self,
        instructor_role_id: int,
        category_id: int,
        transmission_id: int,
    ) -> list[UserSchema]: ...

    @abstractmethod
    async def get_instructors_by_category(
            self,
            instructor_role_id: int,
            category_id: int,
    ) -> list[UserSchema]: ...
