from datetime import date

from pydantic import BaseModel, EmailStr, Field


class StudentPaginatedReadSchema(BaseModel):
    student_id: int
    email: EmailStr = Field(..., min_length=1, max_length=255)
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    patronymic: str | None = Field(None, min_length=1, max_length=50)
    birthday: date
    is_active: bool
    is_email_verified: bool
    needs_practice: bool

    model_config = {"from_attributes": True}


class StudentStudyPlanSchema(BaseModel):
    id: int
    group_id: int
    group_name: str = Field(..., min_length=1, max_length=50)
    category_id: int
    transmission_id: int
    category_transmission_name: str = Field(..., min_length=1, max_length=101)
    passed_theory: bool
    passed_practice: bool
    has_practice_schedule: bool

    model_config = {"from_attributes": True}


class StudentDetailsSchema(StudentPaginatedReadSchema):
    study_plans: list[StudentStudyPlanSchema]


class StudentsPaginatedSchema(BaseModel):
    students: list[StudentPaginatedReadSchema]
    total_students: int

    model_config = {"from_attributes": True}
