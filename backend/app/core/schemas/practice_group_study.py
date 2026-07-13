from datetime import time

from pydantic import BaseModel, Field


class PracticeGroupStudyBaseSchema(BaseModel):
    group_id: int
    transmission_id: int
    practice_lessons_amount: int = Field(20, ge=1, le=100)
    practice_lesson_duration: time = Field(time(hour=2), ge=time(hour=0, minute=30), le=time(hour=8, minute=0))

    model_config = {"from_attributes": True}


class PracticeGroupStudyCreateSchema(PracticeGroupStudyBaseSchema):
    pass


class PracticeGroupStudySchema(PracticeGroupStudyBaseSchema):
    pass
