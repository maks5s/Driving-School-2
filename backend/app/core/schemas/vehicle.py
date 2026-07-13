from pydantic import BaseModel, Field


class VehicleBaseSchema(BaseModel):
    brand: str = Field(..., min_length=1, max_length=50)
    model: str = Field(..., min_length=1, max_length=50)
    manufacture_year: int = Field(2000, ge=1970, le=3000)
    license_plate: str = Field(..., min_length=1, max_length=20)

    model_config = {"from_attributes": True}


class VehicleCreateSchema(VehicleBaseSchema):
    category_id: int
    transmission_id: int


class VehicleCreateInternalSchema(VehicleCreateSchema):
    is_active: bool = Field(True)


class VehicleUpdateSchema(VehicleBaseSchema):
    is_active: bool = Field(True)


class VehicleSchema(VehicleCreateInternalSchema):
    id: int


class VehiclePaginatedReadSchema(VehicleSchema):
    category_transmission_name: str = Field(..., min_length=1, max_length=101)


class VehiclesPaginatedSchema(BaseModel):
    vehicles: list[VehiclePaginatedReadSchema]
    total_vehicles: int

    model_config = {"from_attributes": True}
