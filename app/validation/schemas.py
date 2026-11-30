
from pydantic import BaseModel, ConfigDict, Field, field_validator


class PostSchema(BaseModel):
    """Schema for validating incoming API records."""

    model_config = ConfigDict(
        populate_by_name=True,
        extra="ignore",
        str_strip_whitespace=True,
    )

    id: int = Field(gt=0)
    user_id: int = Field(alias="userId", gt=0)

    title: str = Field(min_length=1, max_length=500)
    body: str = Field(min_length=1, max_length=10000)

    @field_validator("title", "body")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text field cannot contain only whitespace")

        return value


class CleanPostSchema(BaseModel):
    """Schema for records after transformation."""

    model_config = ConfigDict(extra="forbid")

    id: int = Field(gt=0)
    user_id: int = Field(gt=0)
    title: str = Field(min_length=1)
    body: str = Field(min_length=1)
    title_length: int = Field(ge=1)
