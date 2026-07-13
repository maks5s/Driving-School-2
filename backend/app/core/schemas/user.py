from datetime import date, timedelta

from pydantic import BaseModel, EmailStr, Field


class PlainPasswordSchema(BaseModel):
    password: str = Field(..., min_length=4, max_length=60)

    model_config = {"from_attributes": True}


class HashedPasswordSchema(BaseModel):
    hashed_password: str = Field(..., min_length=60, max_length=60)

    model_config = {"from_attributes": True}


class BooleanFieldsSchema(BaseModel):
    is_active: bool = Field(True)
    is_email_verified: bool = Field(False)

    model_config = {"from_attributes": True}


class UserBaseSchema(BaseModel):
    email: EmailStr = Field(..., min_length=1, max_length=255)
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    patronymic: str | None = Field(None, min_length=1, max_length=50)
    birthday: date = Field(date.today() - timedelta(days=18 * 365), le=date.today() - timedelta(days=16*365))

    model_config = {"from_attributes": True}


class InstructorCreateSchema(UserBaseSchema):
    pass


class UserCreateSchema(UserBaseSchema, PlainPasswordSchema):
    pass


class UserCreateInternalSchema(UserBaseSchema, BooleanFieldsSchema, HashedPasswordSchema):
    role_id: int


class UserUpdateSchema(UserBaseSchema):
    pass


class UserUpdateInternalSchema(UserBaseSchema, BooleanFieldsSchema, HashedPasswordSchema):
    pass


class UserSchema(UserCreateInternalSchema):
    id: int


class UserReadSchema(UserBaseSchema, BooleanFieldsSchema):
    role_id: int
    id: int


class UserLoginSchema(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=4, max_length=60)

    model_config = {"from_attributes": True}


class UserJWTSchema(BaseModel):
    id: int
    email: EmailStr
    role: str

    model_config = {"from_attributes": True}


class ChangePasswordBody(BaseModel):
    old_password: str = Field(..., min_length=4, max_length=60)
    new_password: str = Field(..., min_length=4, max_length=60)
