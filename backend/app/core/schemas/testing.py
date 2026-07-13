from pydantic import BaseModel, Field, model_validator


class TestingOptionSchema(BaseModel):
    id: int
    text: str

    model_config = {"from_attributes": True}


class TestingBaseSchema(BaseModel):
    theme_id: int
    question: str = Field(..., min_length=1, max_length=500)
    options: list[TestingOptionSchema]
    answer_id: int
    image_url: str | None = Field(None, min_length=1, max_length=255)

    model_config = {"from_attributes": True}


class TestingCreateSchema(TestingBaseSchema):
    pass


class TestingSchema(TestingBaseSchema):
    id: int


class TestingThemeSchema(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class SubmitAnswerSchema(BaseModel):
    test_id: int
    correct: bool


class TestingThemeStatsSchema(BaseModel):
    theme_id: int
    theme_name: str
    total: int
    answered: int
    unanswered: int
    incorrect: int


class TestingUploadItemSchema(BaseModel):
    theme: str = Field(..., min_length=1, max_length=255)
    question: str = Field(..., min_length=1, max_length=500)
    options: list[TestingOptionSchema] = Field(..., min_length=2)
    answer_id: int
    image_path: str | None = None

    @model_validator(mode="after")
    def validate_answer_id_in_options(self) -> "TestingUploadItemSchema":
        option_ids = {opt.id for opt in self.options}
        if self.answer_id not in option_ids:
            raise ValueError(
                f"answer_id {self.answer_id} is not among option ids {sorted(option_ids)}"
            )
        return self


class TestingUploadSchema(BaseModel):
    tests: list[TestingUploadItemSchema]
