"""Commit-related value objects - CommitCount and CommitDetails."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class CommitCount(BaseModel):
    """Value object representing a count of commits.

    This is an immutable value object that encapsulates commit counting logic.
    Uses Pydantic for validation.
    """

    total: int = Field(description="Total number of commits")
    this_week: int = Field(description="Commits in the current week")
    this_month: int = Field(description="Commits in the current month")
    this_year: int = Field(description="Commits in the current year")

    @field_validator("total", "this_week", "this_month", "this_year")
    @classmethod
    def validate_non_negative(cls, v: int) -> int:
        """Ensure all counts are non-negative."""
        if v < 0:
            raise ValueError("cannot be negative")
        return v

    def __eq__(self, other: object) -> bool:
        """Two CommitCount objects are equal if all counts match."""
        if not isinstance(other, CommitCount):
            return False
        return (
            self.total == other.total
            and self.this_week == other.this_week
            and self.this_month == other.this_month
            and self.this_year == other.this_year
        )

    def __hash__(self) -> int:
        """Hash based on all count fields."""
        return hash((self.total, self.this_week, self.this_month, self.this_year))


class CommitDetails(BaseModel):
    """Value object representing detailed commit information.

    Provides detailed breakdown of commit activity including
    author information and commit metadata.
    """

    sha: str = Field(description="Full SHA hash")
    message: str = Field(description="Commit message")
    author: str = Field(description="Commit author username")
    authored_at: datetime = Field(description="When the commit was authored")
    committed_at: datetime = Field(description="When the commit was committed")
    additions: int = Field(description="Lines added")
    deletions: int = Field(description="Lines deleted")

    @field_validator("additions", "deletions")
    @classmethod
    def validate_non_negative(cls, v: int) -> int:
        """Ensure line counts are non-negative."""
        if v < 0:
            raise ValueError("cannot be negative")
        return v

    @field_validator("message", "author")
    @classmethod
    def validate_not_empty(cls, v: str) -> str:
        """Ensure string fields are not empty."""
        if not v:
            raise ValueError("min_length")
        return v

    @field_validator("sha")
    @classmethod
    def validate_sha_format(cls, v: str) -> str:
        """Validate SHA is 40-42 hex characters."""
        if len(v) < 40:
            raise ValueError("min_length")
        if len(v) > 42:
            raise ValueError("max_length")
        if not all(c in "0123456789abcdef" for c in v.lower()):
            raise ValueError("SHA must be a valid 40-character hex string")
        return v

    @property
    def net_lines(self) -> int:
        """Calculate net lines changed (additions - deletions)."""
        return self.additions - self.deletions

    @property
    def impact_score(self) -> int:
        """Calculate an impact score based on lines changed."""
        return self.additions + self.deletions

    def __eq__(self, other: object) -> bool:
        """Two CommitDetails are equal if they have the same SHA."""
        if not isinstance(other, CommitDetails):
            return False
        return self.sha == other.sha

    def __hash__(self) -> int:
        """Hash based on SHA."""
        return hash(self.sha)
