from datetime import date

from pydantic import BaseModel, EmailStr, Field


class InstructorPaginatedReadSchema(BaseModel):
    instructor_id: int
    email: EmailStr = Field(..., min_length=1, max_length=255)
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    patronymic: str | None = Field(None, min_length=1, max_length=50)
    birthday: date
    is_active: bool
    is_email_verified: bool

    model_config = {"from_attributes": True}


class InstructorQualificationSchema(BaseModel):
    category_id: int
    transmission_id: int
    category_transmission_name: str = Field(..., min_length=1, max_length=101)

    model_config = {"from_attributes": True}


class InstructorDetailsSchema(InstructorPaginatedReadSchema):
    qualifications: list[InstructorQualificationSchema]


class InstructorsPaginatedSchema(BaseModel):
    instructors: list[InstructorPaginatedReadSchema]
    total_instructors: int

    model_config = {"from_attributes": True}
