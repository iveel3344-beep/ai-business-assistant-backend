from pydantic import BaseModel, Field


class BusinessCreate(BaseModel):
    business_name: str = Field(min_length=2, max_length=150)
    industry: str = Field(min_length=2, max_length=100)
    description: str | None = None
    preferred_language: str = Field(default="mn", max_length=10)


class BusinessUpdate(BaseModel):
    business_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )
    industry: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )
    description: str | None = None
    preferred_language: str | None = Field(
        default=None,
        max_length=10,
    )


class BusinessResponse(BaseModel):
    id: int
    business_name: str
    industry: str
    description: str | None
    preferred_language: str
    owner_id: int

    class Config:
        from_attributes = True