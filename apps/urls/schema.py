from pydantic import BaseModel, Field, HttpUrl


class LinkCreate(BaseModel):
    long_url: HttpUrl
    alias: str | None = Field(default=None, min_length=3, max_length=10)

class LinkResponse(BaseModel):
    message: str = "Short link successfuly created."
    short_url: HttpUrl