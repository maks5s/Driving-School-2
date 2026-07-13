from pydantic import BaseModel, Field


class StudyPlanBaseSchema(BaseModel):
    passed_theory: bool = Field(False)
    passed_practice: bool = Field(False)

    model_config = {"from_attributes": True}


class StudyPlanCreateSchema(StudyPlanBaseSchema):
    student_id: int
    category_id: int
    transmission_id: int
    group_id: int


class StudyPlanUpdateSchema(StudyPlanBaseSchema):
    pass


class StudyPlanSchema(StudyPlanCreateSchema):
    id: int
