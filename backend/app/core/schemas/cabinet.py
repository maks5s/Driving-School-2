from pydantic import BaseModel, Field


class CabinetBaseSchema(BaseModel):
    name: str = Field(..., max_length=50, min_length=1)
    capacity: int = Field(..., ge=1)

    model_config = {"from_attributes": True}


class CabinetCreateSchema(CabinetBaseSchema):
    pass


class CabinetCreateInternalSchema(CabinetBaseSchema):
    is_active: bool = Field(True)


class CabinetUpdateSchema(CabinetCreateInternalSchema):
    pass


class CabinetSchema(CabinetCreateInternalSchema):
    id: int


class CabinetPaginatedReadSchema(CabinetSchema):
    pass


class CabinetsPaginatedSchema(BaseModel):
    cabinets: list[CabinetPaginatedReadSchema]
    total_cabinets: int

    model_config = {"from_attributes": True}
