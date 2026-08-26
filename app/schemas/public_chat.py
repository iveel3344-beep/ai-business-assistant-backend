from pydantic import BaseModel, Field


class PublicChatRequest(BaseModel):
    business_id: int = Field(gt=0)

    session_id: str = Field(
        min_length=1,
        max_length=100,
    )

    message: str = Field(
        min_length=1,
        max_length=4000,
    )


class PublicChatResponse(BaseModel):
    reply: str