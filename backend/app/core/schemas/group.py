from datetime import date, time

from pydantic import BaseModel, Field

from core.enums import GroupStudyStatus


class GroupBaseSchema(BaseModel):
    name: str = Field(..., max_length=50, min_length=1)
    instructor_id: int

    model_config = {"from_attributes": True}


class GroupCreateSchema(GroupBaseSchema):
    category_id: int
    transmission_ids: list[int] = Field(..., min_length=1)
    max_students: int = Field(..., ge=1)


class GroupCreateInternalSchema(GroupBaseSchema):
    category_id: int
    created_date: date = Field(date.today(), le=date.today())
    study_status: GroupStudyStatus = Field(GroupStudyStatus.CREATED)
    theory_lessons_amount: int = Field(20, ge=1, le=100)
    theory_lesson_duration: time = Field(time(hour=2), ge=time(hour=0, minute=30), le=time(hour=8, minute=0))
    max_students: int = Field(..., ge=1)


class GroupUpdateSchema(GroupBaseSchema):
    study_status: GroupStudyStatus = Field(GroupStudyStatus.STUDYING)
    max_students: int | None = Field(None, ge=1)


class GroupSchema(GroupCreateInternalSchema):
    id: int


class GroupPaginatedReadSchema(BaseModel):
    id: int
    name: str = Field(..., min_length=1, max_length=50)
    category_name: str = Field(..., min_length=1, max_length=50)
    created_date: date
    study_status: GroupStudyStatus
    needs_schedule: bool
    max_students: int
    current_students_count: int

    model_config = {"from_attributes": True}


class GroupPracticeStudySchema(BaseModel):
    transmission_id: int
    transmission_name: str = Field(..., min_length=1, max_length=50)
    practice_lessons_amount: int
    practice_lesson_duration: time

    model_config = {"from_attributes": True}


class GroupDetailsSchema(GroupPaginatedReadSchema):
    theory_lessons_amount: int
    theory_lesson_duration: time
    practice_studies: list[GroupPracticeStudySchema]


class GroupsPaginatedSchema(BaseModel):
    groups: list[GroupPaginatedReadSchema]
    total_groups: int

    model_config = {"from_attributes": True}
