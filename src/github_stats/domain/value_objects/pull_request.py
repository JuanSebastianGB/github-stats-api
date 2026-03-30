"""Pull request value objects - PRStatus and PRDetails."""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class PRStatus(str, Enum):
    """Enumeration of possible pull request statuses."""

    OPEN = "open"
    MERGED = "merged"
    CLOSED = "closed"
    DRAFT = "draft"

    def __str__(self) -> str:
        return self.value


class PRDetails(BaseModel):
    """Value object representing detailed pull request information.

    Encapsulates all relevant PR metadata including status,
    timing, and review information.
    """

    pr_number: int = Field(description="Pull request number")
    title: str = Field(description="PR title")
    description: Optional[str] = Field(default=None, description="PR body/description")
    status: PRStatus = Field(description="Current PR status")
    author: str = Field(description="PR author username")
    created_at: datetime = Field(description="When the PR was created")
    updated_at: datetime = Field(description="When the PR was last updated")
    merged_at: Optional[datetime] = Field(
        default=None, description="When the PR was merged"
    )
    closed_at: Optional[datetime] = Field(
        default=None, description="When the PR was closed"
    )
    additions: int = Field(description="Lines added")
    deletions: int = Field(description="Lines deleted")
    changed_files: int = Field(description="Number of files changed")
    commits_count: int = Field(description="Number of commits")
    review_comments: int = Field(default=0, description="Number of review comments")
    is_draft: bool = Field(default=False, description="Whether this is a draft PR")
    labels: list[str] = Field(default_factory=list, description="PR labels")

    @field_validator("pr_number", "changed_files", "commits_count")
    @classmethod
    def validate_positive(cls, v: int) -> int:
        """Ensure these fields are positive."""
        if v <= 0:
            raise ValueError("Input should be greater than 0")
        return v

    @field_validator("additions", "deletions", "review_comments")
    @classmethod
    def validate_non_negative(cls, v: int) -> int:
        """Ensure line counts are non-negative."""
        if v < 0:
            raise ValueError("cannot be negative")
        return v

    @field_validator("title", "author")
    @classmethod
    def validate_not_empty(cls, v: str) -> str:
        """Ensure string fields are not empty."""
        if not v:
            raise ValueError("min_length")
        return v

    @field_validator("labels", mode="before")
    @classmethod
    def validate_labels(cls, v: Optional[list]) -> list[str]:
        """Ensure labels is a list."""
        if v is None:
            return []
        return list(v)

    @property
    def is_merged(self) -> bool:
        """Check if the PR was merged."""
        return self.status == PRStatus.MERGED

    @property
    def is_open(self) -> bool:
        """Check if the PR is currently open."""
        return self.status == PRStatus.OPEN

    @property
    def net_lines(self) -> int:
        """Calculate net lines changed (additions - deletions)."""
        return self.additions - self.deletions

    @property
    def total_changes(self) -> int:
        """Calculate total lines changed."""
        return self.additions + self.deletions

    @property
    def time_to_merge(self) -> Optional[float]:
        """Calculate time to merge in days, if merged."""
        if not self.merged_at or not self.created_at:
            return None
        delta = self.merged_at - self.created_at
        return delta.total_seconds() / 86400  # Convert to days

    def has_label(self, label: str) -> bool:
        """Check if the PR has a specific label."""
        return label.lower() in [label.lower() for label in self.labels]

    def __eq__(self, other: object) -> bool:
        """Two PRDetails are equal if they have the same pr_number and author."""
        if not isinstance(other, PRDetails):
            return False
        return self.pr_number == other.pr_number and self.author == other.author

    def __hash__(self) -> int:
        """Hash based on pr_number and author."""
        return hash((self.pr_number, self.author))
