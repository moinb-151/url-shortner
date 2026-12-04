from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl, computed_field
from uuid_utils.compat import UUID

from config.config import settings


class LinkCreate(BaseModel):
    long_url: HttpUrl
    alias: str | None = Field(default=None, min_length=3, max_length=10)


class LinkResponse(BaseModel):
    message: str = "Short link successfuly created."
    short_url: HttpUrl


class UrlResponse(BaseModel):
    id: UUID
    long_url: HttpUrl
    alias: str
    is_active: bool
    clicks: int
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def short_url(self) -> str:
        return f"{settings.BASE_URL}/{self.alias}"

    model_config = {"from_attributes": True}


class PaginationMetaData(BaseModel):
    total: int
    skip: int
    limit: int
    has_more: bool


class UrlListResponse(BaseModel):
    items: list[UrlResponse]
    pagination: PaginationMetaData


class UrlUpdate(BaseModel):
    long_url: HttpUrl | None = None
    alias: str | None = None

class UrlStatusUpdate(BaseModel):
    is_active: bool

class AnalyticsOverview(BaseModel):
    total_urls: int
    total_clicks: int
    active_urls: int
    inactive_urls: int