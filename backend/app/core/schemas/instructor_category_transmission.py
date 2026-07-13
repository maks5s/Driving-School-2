from pydantic import BaseModel


class InstructorCategoryTransmissionBaseSchema(BaseModel):
    instructor_id: int
    category_id: int
    transmission_id: int

    model_config = {"from_attributes": True}


class InstructorCategoryTransmissionCreateSchema(InstructorCategoryTransmissionBaseSchema):
    pass


class InstructorCategoryTransmissionSchema(InstructorCategoryTransmissionBaseSchema):
    pass


class AddQualificationBody(BaseModel):
    category_id: int
    transmission_id: int
