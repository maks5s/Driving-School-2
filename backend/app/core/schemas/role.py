from pydantic import BaseModel, Field


class RoleBaseSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)

    model_config = {"from_attributes": True}


class RoleSchema(RoleBaseSchema):
    id: int
