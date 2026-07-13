from pydantic import BaseModel, Field


class TransmissionBaseSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)

    model_config = {"from_attributes": True}


class TransmissionCreateSchema(TransmissionBaseSchema):
    pass


class TransmissionUpdateSchema(TransmissionBaseSchema):
    pass


class TransmissionSchema(TransmissionBaseSchema):
    id: int


class TransmissionPaginatedReadSchema(TransmissionSchema):
    pass


class TransmissionsPaginatedSchema(BaseModel):
    transmissions: list[TransmissionPaginatedReadSchema]
    total_transmissions: int

    model_config = {"from_attributes": True}
