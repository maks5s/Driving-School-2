from datetime import time

from pydantic import BaseModel, Field


class CategoryBaseSchema(BaseModel):
    name: str = Field(..., max_length=50, min_length=1)
    theory_lessons_amount: int = Field(20, ge=1, le=100)
    theory_lesson_duration: time = Field(time(hour=2), ge=time(hour=0, minute=30), le=time(hour=8, minute=0))
    age_to_get: int = Field(18, ge=1, le=100)

    model_config = {"from_attributes": True}


class CategoryCreateSchema(CategoryBaseSchema):
    pass


class CategoryUpdateSchema(CategoryBaseSchema):
    pass


class CategorySchema(CategoryBaseSchema):
    id: int


class CategoryPaginatedReadSchema(CategorySchema):
    pass


class CategoriesPaginatedSchema(BaseModel):
    categories: list[CategoryPaginatedReadSchema]
    total_categories: int

    model_config = {"from_attributes": True}
