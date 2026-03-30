"""Domain events for GitHub Stats - Milestones and Language Changes."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class MilestoneType(str, Enum):
    """Enumeration of milestone types."""

    CONTRIBUTION_COUNT = "contribution_count"
    STREAK_MILESTONE = "streak_milestone"
    FIRST_CONTRIBUTION = "first_contribution"
    LANGUAGE_MASTER = "language_master"
    PR_MERGED = "pr_merged"
    REPOSITORY_CREATED = "repository_created"
    STAR_REACHED = "star_reached"
    FORK_REACHED = "fork_reached"


@dataclass(frozen=True)
class MilestoneEvent:
    """Domain event representing a milestone achievement.

    This is a simple dataclass representing something notable
    that happened in the domain - a milestone achieved by a developer
    or repository.
    """

    event_id: str
    milestone_type: MilestoneType
    developer_id: str
    repository_id: Optional[str]
    achieved_at: datetime
    value: int
    description: str

    def __post_init__(self) -> None:
        """Validate milestone event data."""
        if not self.event_id:
            raise ValueError("event_id cannot be empty")
        if not self.developer_id:
            raise ValueError("developer_id cannot be empty")
        if self.value < 0:
            raise ValueError("value cannot be negative")

    @property
    def is_contribution_milestone(self) -> bool:
        """Check if this is a contribution count milestone."""
        return self.milestone_type == MilestoneType.CONTRIBUTION_COUNT

    @property
    def is_streak_milestone(self) -> bool:
        """Check if this is a streak milestone."""
        return self.milestone_type == MilestoneType.STREAK_MILESTONE


class LanguageChangedEvent(BaseModel):
    """Domain event representing a change in language percentages.

    Tracks when a developer's or repository's language distribution
    changes significantly.
    """

    event_id: str = Field(min_length=1, description="Unique event identifier")
    developer_id: Optional[str] = Field(
        default=None, description="Developer ID if this relates to a developer"
    )
    repository_id: Optional[str] = Field(
        default=None, description="Repository ID if this relates to a repository"
    )
    previous_languages: dict[str, float] = Field(
        default_factory=dict, description="Previous language percentages"
    )
    new_languages: dict[str, float] = Field(
        default_factory=dict, description="New language percentages"
    )
    changed_at: datetime = Field(description="When the change occurred")
    trigger: str = Field(min_length=1, description="What triggered the language change")

    @property
    def primary_language_changed(self) -> bool:
        """Check if the primary language changed."""
        prev_primary = (
            max(self.previous_languages, key=self.previous_languages.get)
            if self.previous_languages
            else None
        )
        new_primary = (
            max(self.new_languages, key=self.new_languages.get)
            if self.new_languages
            else None
        )
        return prev_primary != new_primary

    @property
    def language_differences(self) -> dict[str, float]:
        """Calculate the difference in percentages for each language."""
        all_languages = set(self.previous_languages.keys()) | set(
            self.new_languages.keys()
        )
        return {
            lang: self.new_languages.get(lang, 0) - self.previous_languages.get(lang, 0)
            for lang in all_languages
        }

    def __eq__(self, other: object) -> bool:
        """Two events are equal if they have the same event_id."""
        if not isinstance(other, LanguageChangedEvent):
            return False
        return self.event_id == other.event_id

    def __hash__(self) -> int:
        """Hash based on event_id."""
        return hash(self.event_id)
