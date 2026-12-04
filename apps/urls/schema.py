from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl, computed_field
from uuid_utils.compat import UUID

from config.config import settings


class LinkCreate(BaseModel):
    long_url: HttpUrl = Field(
        description="The destination URL to shorten.",
        examples=["https://www.python.org/"],
    )
    alias: str | None = Field(
        default=None,
        min_length=3,
        max_length=10,
        description=(
            "Optional custom short code. If omitted, one is generated. "
            "When provided, it must be 3–10 characters."
        ),
        examples=["pyjobs"],
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"long_url": "https://www.python.org/", "alias": "pyjobs"}
            ]
        }
    }


class LinkResponse(BaseModel):
    message: str = Field(
        default="Short link successfuly created.",
        description="Indicates that the short link was created.",
    )
    short_url: HttpUrl = Field(
        description="The complete public short URL.",
        examples=["https://go.example.com/pyjobs"],
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "message": "Short link successfuly created.",
                    "short_url": "https://go.example.com/pyjobs",
                }
            ]
        }
    }


class UrlResponse(BaseModel):
    id: UUID = Field(description="Unique identifier for the shortened URL.")
    long_url: HttpUrl = Field(description="The destination URL.")
    alias: str = Field(description="The short code used in the public URL.")
    is_active: bool = Field(
        description="Whether the public short link is currently active."
    )
    clicks: int = Field(description="Number of successful redirects recorded.")
    created_at: datetime = Field(description="When the short URL was created.")
    updated_at: datetime = Field(description="When the short URL was last updated.")

    @computed_field(description="The complete public short URL.")
    @property
    def short_url(self) -> str:
        return f"{settings.BASE_URL}/{self.alias}"

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "id": "0190a123-4567-7890-abcd-ef0123456789",
                    "long_url": "https://www.python.org/",
                    "alias": "pyjobs",
                    "is_active": True,
                    "clicks": 42,
                    "created_at": "2025-01-15T10:30:00Z",
                    "updated_at": "2025-01-16T08:15:00Z",
                    "short_url": "https://go.example.com/pyjobs",
                }
            ]
        },
    }


class PaginationMetaData(BaseModel):
    total: int = Field(description="Total number of URLs owned by the user.")
    skip: int = Field(description="Number of URLs skipped for this page.")
    limit: int = Field(description="Maximum number of URLs requested for this page.")
    has_more: bool = Field(description="Whether additional URLs remain.")


class UrlListResponse(BaseModel):
    items: list[UrlResponse] = Field(description="URLs included in this page.")
    pagination: PaginationMetaData = Field(description="Pagination details.")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "items": [
                        {
                            "id": "0190a123-4567-7890-abcd-ef0123456789",
                            "long_url": "https://www.python.org/",
                            "alias": "pyjobs",
                            "is_active": True,
                            "clicks": 42,
                            "created_at": "2025-01-15T10:30:00Z",
                            "updated_at": "2025-01-16T08:15:00Z",
                            "short_url": "https://go.example.com/pyjobs",
                        }
                    ],
                    "pagination": {
                        "total": 1,
                        "skip": 0,
                        "limit": 10,
                        "has_more": False,
                    },
                }
            ]
        }
    }


class UrlUpdate(BaseModel):
    long_url: HttpUrl | None = Field(
        default=None,
        description="Optional replacement destination URL.",
        examples=["https://www.python.org/downloads/"],
    )
    alias: str | None = Field(
        default=None,
        description="Optional replacement short code.",
        examples=["pyjobs"],
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "long_url": "https://www.python.org/downloads/",
                    "alias": "pyjobs",
                }
            ]
        }
    }

class UrlStatusUpdate(BaseModel):
    is_active: bool = Field(
        description="Set to true to activate the short URL or false to deactivate it.",
        examples=[False],
    )

    model_config = {
        "json_schema_extra": {"examples": [{"is_active": False}]}
    }

class AnalyticsOverview(BaseModel):
    total_urls: int = Field(description="Total number of URLs owned by the user.")
    total_clicks: int = Field(description="Total recorded clicks across those URLs.")
    active_urls: int = Field(description="Number of currently active URLs.")
    inactive_urls: int = Field(description="Number of currently inactive URLs.")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "total_urls": 12,
                    "total_clicks": 348,
                    "active_urls": 10,
                    "inactive_urls": 2,
                }
            ]
        }
    }