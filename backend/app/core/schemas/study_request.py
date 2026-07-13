from pydantic import BaseModel, Field, EmailStr

from core.enums import StudyRequestStatus


class StudyRequestBaseSchema(BaseModel):
    request_status: StudyRequestStatus = Field(StudyRequestStatus.PENDING)

    model_config = {"from_attributes": True}


class StudyRequestCreateSchema(StudyRequestBaseSchema):
    student_id: int
    category_id: int
    transmission_id: int


class StudyRequestUpdateSchema(StudyRequestBaseSchema):
    pass


class StudyRequestSchema(StudyRequestCreateSchema):
    id: int


class StudyRequestPaginatedReadSchema(StudyRequestSchema):
    email: EmailStr = Field(..., min_length=1, max_length=255)
    student_initials: str = Field(..., min_length=1, max_length=56)
    category_transmission_name: str = Field(..., min_length=1, max_length=101)


class StudyRequestsPaginatedSchema(BaseModel):
    study_requests: list[StudyRequestPaginatedReadSchema]
    total_study_requests: int

    model_config = {"from_attributes": True}


class UpdateRequestBody(StudyRequestUpdateSchema):
    group_id: int | None = None
