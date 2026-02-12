"""Pydantic schemas for error responses.

Constitution Principle VI: Graceful Error Handling
User-friendly error messages without exposing internal implementation details.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Error detail schema.

    Attributes:
        code: Error code (e.g., INVALID_USER_ID, CONVERSATION_NOT_FOUND)
        message: User-friendly error message
        details: Optional additional context
    """

    code: str = Field(..., description="Error code")
    message: str = Field(..., description="User-friendly error message")
    details: Optional[str] = Field(default=None, description="Additional error context")


class ErrorResponse(BaseModel):
    """Error response schema for all API errors.

    Constitution Principle VI: Graceful Error Handling
    No stack traces or technical details exposed.

    Attributes:
        error: Error details
        request_id: Unique request identifier for debugging
        timestamp: When the error occurred (ISO 8601 UTC)
    """

    error: ErrorDetail = Field(..., description="Error details")
    request_id: str = Field(..., description="Unique request identifier")
    timestamp: datetime = Field(..., description="Error timestamp (UTC)")

    class Config:
        json_schema_extra = {
            "example": {
                "error": {
                    "code": "CONVERSATION_NOT_FOUND",
                    "message": "Conversation not found",
                    "details": "No conversation exists with ID 7c9e6679-... for this user"
                },
                "request_id": "d4e5f6a7-b8c9-0123-def1-234567890123",
                "timestamp": "2026-02-09T16:40:00Z"
            }
        }
