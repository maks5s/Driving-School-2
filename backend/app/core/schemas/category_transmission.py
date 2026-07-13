from datetime import time

from pydantic import BaseModel, Field


class CategoryTransmissionBaseSchema(BaseModel):
    practice_lessons_amount: int = Field(20, ge=1, le=100)
    practice_lesson_duration: time = Field(time(hour=2), ge=time(hour=0, minute=30), le=time(hour=8, minute=0))
    description: str = Field(..., max_length=255, min_length=1)

    model_config = {"from_attributes": True}


class CategoryTransmissionCreateSchema(CategoryTransmissionBaseSchema):
    category_id: int
    transmission_id: int


class CategoryTransmissionCreateInternalSchema(CategoryTransmissionCreateSchema):
    is_active: bool


class CategoryTransmissionUpdateSchema(CategoryTransmissionBaseSchema):
    is_active: bool


class CategoryTransmissionSchema(CategoryTransmissionCreateInternalSchema):
    pass


class CategoryTransmissionPaginatedReadSchema(BaseModel):
    category_id: int
    transmission_id: int
    category_transmission_name: str = Field(..., min_length=1, max_length=101)
    theory_lessons_amount: int = Field(20, ge=1, le=100)
    theory_lesson_duration: time = Field(time(hour=2), ge=time(hour=0, minute=30), le=time(hour=8, minute=0))
    age_to_get: int = Field(18, ge=1, le=100)
    practice_lessons_amount: int = Field(20, ge=1, le=100)
    practice_lesson_duration: time = Field(time(hour=2), ge=time(hour=0, minute=30), le=time(hour=8, minute=0))
    is_active: bool

    model_config = {"from_attributes": True}


class CategoryTransmissionDetailsSchema(CategoryTransmissionPaginatedReadSchema):
    description: str = Field(..., max_length=255, min_length=1)


class CategoryTransmissionsPaginatedSchema(BaseModel):
    category_transmissions: list[CategoryTransmissionPaginatedReadSchema]
    total_category_transmissions: int

    model_config = {"from_attributes": True}

