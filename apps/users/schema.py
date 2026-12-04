from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, model_validator
from uuid_utils.compat import UUID


class UserCreate(BaseModel):
    name: str = Field(
        min_length=3,
        max_length=50,
        description="The user's display name.",
        examples=["Ada Lovelace"],
    )
    email: EmailStr = Field(
        description="The user's email address. It must not already be registered.",
        examples=["ada@example.com"],
    )
    password: str = Field(
        min_length=8,
        max_length=128,
        description="The account password (8–128 characters).",
        examples=["correct-horse-battery"],
    )
    confirm_password: str = Field(
        min_length=8,
        max_length=128,
        description="Must exactly match `password`.",
        examples=["correct-horse-battery"],
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Ada Lovelace",
                    "email": "ada@example.com",
                    "password": "correct-horse-battery",
                    "confirm_password": "correct-horse-battery",
                }
            ]
        }
    }

    @model_validator(mode="after")
    def validate_passwords(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


class UserResponse(BaseModel):
    id: UUID = Field(description="Unique identifier for the user.")
    name: str = Field(description="The user's display name.")
    email: str = Field(description="The registered email address.")
    created_at: datetime = Field(description="When the account was created.")
    updated_at: datetime = Field(description="When the account was last updated.")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "id": "0190a123-4567-7890-abcd-ef0123456789",
                    "name": "Ada Lovelace",
                    "email": "ada@example.com",
                    "created_at": "2025-01-15T10:30:00Z",
                    "updated_at": "2025-01-15T10:30:00Z",
                }
            ]
        },
    }

class UserLogin(BaseModel):
    email: EmailStr = Field(
        description="The email address used when registering.",
        examples=["ada@example.com"],
    )
    password: str = Field(
        description="The account password.",
        examples=["correct-horse-battery"],
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "ada@example.com",
                    "password": "correct-horse-battery",
                }
            ]
        }
    }

class LoginResponse(BaseModel):
    message: str = Field(
        default="Login successful",
        description="Indicates that authentication succeeded.",
    )
    access_token: str = Field(
        description="JWT access token for authenticated API requests."
    )
    refresh_token: str = Field(description="JWT refresh token.")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "message": "Login successful",
                    "access_token": "eyJ...access-token",
                    "refresh_token": "eyJ...refresh-token",
                }
            ]
        }
    }