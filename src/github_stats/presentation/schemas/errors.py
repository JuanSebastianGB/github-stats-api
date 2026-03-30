"""Error schemas for the API."""

from typing import Optional

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Detailed error information."""

    code: str = Field(..., description="Error code")
    message: str = Field(..., description="Human-readable error message")
    field: Optional[str] = Field(None, description="Field that caused the error")


class ErrorResponse(BaseModel):
    """Standard error response."""

    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[list[ErrorDetail]] = Field(
        None, description="Detailed error information"
    )
    request_id: Optional[str] = Field(None, description="Request ID for debugging")


class RateLimitErrorResponse(ErrorResponse):
    """Rate limit error response with reset information."""

    reset_timestamp: Optional[int] = Field(
        None, description="Unix timestamp when rate limit resets"
    )
    limit: Optional[int] = Field(None, description="Rate limit for the resource")


# HTTP Exception handlers will use these schemas
# FastAPI will automatically convert these to JSON responses
