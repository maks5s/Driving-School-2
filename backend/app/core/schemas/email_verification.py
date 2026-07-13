from datetime import datetime

from pydantic import BaseModel, Field


class EmailVerificationBaseSchema(BaseModel):
    user_id: int
    token: str = Field(..., max_length=36, min_length=36)
    issue_at: datetime

    model_config = {"from_attributes": True}


class EmailVerificationCreateSchema(EmailVerificationBaseSchema):
    pass


class EmailVerificationSchema(EmailVerificationBaseSchema):
    id: int
