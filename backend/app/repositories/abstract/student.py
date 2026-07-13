from abc import ABC, abstractmethod

from core.schemas.study_request import (
    StudyRequestSchema,
    StudyRequestCreateSchema,
    StudyRequestUpdateSchema,
)
from core.schemas.study_plan import (
    StudyPlanSchema,
    StudyPlanCreateSchema,
    StudyPlanUpdateSchema,
)
from core.schemas.student import StudentPaginatedReadSchema, StudentDetailsSchema
from core.schemas.study_request import StudyRequestPaginatedReadSchema
from core.enums import StudyRequestStatus


class AbstractStudentRepository(ABC):
    # --- StudyRequest ---
    @abstractmethod
    async def get_request_by_id(self, request_id: int) -> StudyRequestSchema | None: ...

    @abstractmethod
    async def get_requests_by_student(self, student_id: int) -> list[StudyRequestSchema]: ...

    @abstractmethod
    async def get_pending_request_by_student(
        self,
        student_id: int
    ) -> StudyRequestSchema: ...

    @abstractmethod
    async def get_accepted_request_by_student_category_transmission(
        self,
        student_id: int,
        category_id: int,
        transmission_id: int
    ) -> StudyRequestSchema: ...

    @abstractmethod
    async def create_request(self, data: StudyRequestCreateSchema) -> StudyRequestSchema: ...

    @abstractmethod
    async def update_request(self, request_id: int, data: StudyRequestUpdateSchema) -> StudyRequestSchema | None: ...

    # --- StudyPlan ---
    @abstractmethod
    async def get_plan_by_id(self, plan_id: int) -> StudyPlanSchema | None: ...

    @abstractmethod
    async def get_plan_by_student_category_transmission(
        self,
        student_id: int,
        category_id: int,
        transmission_id: int
    ) -> StudyPlanSchema | None: ...

    @abstractmethod
    async def get_not_finished_plan_by_student(self, student_id: int) -> StudyPlanSchema | None: ...

    @abstractmethod
    async def create_plan(self, data: StudyPlanCreateSchema) -> StudyPlanSchema: ...

    @abstractmethod
    async def update_plan(self, plan_id: int, data: StudyPlanUpdateSchema) -> StudyPlanSchema | None: ...

    # --- Paginated / Detail ---

    @abstractmethod
    async def get_students_paginated(
        self,
        student_role_id: int,
        search: str | None,
        category_id: int | None,
        transmission_id: int | None,
        is_studying: bool | None,
        only_without_schedule: bool,
        sort_by: str,
        sort_order: str,
        page_size: int,
        page_number: int,
    ) -> tuple[list[StudentPaginatedReadSchema], int]: ...

    @abstractmethod
    async def get_student_with_plans(self, student_id: int) -> StudentDetailsSchema | None: ...

    # --- StudyRequests Paginated ---
    @abstractmethod
    async def get_requests_paginated(
        self,
        request_status: StudyRequestStatus | None,
        page_size: int,
        page_number: int,
    ) -> tuple[list[StudyRequestPaginatedReadSchema], int]: ...
