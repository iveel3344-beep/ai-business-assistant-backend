from pydantic import BaseModel


class PublicBusinessResponse(BaseModel):
    id: int
    business_name: str
    industry: str
    preferred_language: str

    class Config:
        from_attributes = True