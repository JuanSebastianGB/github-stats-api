"""DeveloperProfile aggregate - represents a developer with their stats."""

from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from github_stats.domain.entities.contribution import Contribution
from github_stats.domain.value_objects.language_stats import LanguagePercentages


@dataclass(frozen=True)
class DeveloperProfile:
    """Aggregate root representing a developer's profile and statistics.

    A DeveloperProfile aggregates:
    - Basic identity information
    - Contribution history
    - Aggregated statistics

    This is the main aggregate in the domain, containing contributions
    as part of its state.
    """

    developer_id: str
    username: str
    contributions: tuple[Contribution, ...] = field(default_factory=tuple)
    primary_language: Optional[str] = None
    languages: LanguagePercentages = field(default_factory=LanguagePercentages.empty)
    total_contributions: int = 0
    longest_streak: int = 0
    current_streak: int = 0
    first_contribution_date: Optional[date] = None
    last_contribution_date: Optional[date] = None

    def __post_init__(self) -> None:
        """Validate developer profile data after initialization."""
        if not self.developer_id:
            raise ValueError("developer_id cannot be empty")
        if not self.username:
            raise ValueError("username cannot be empty")
        if self.total_contributions < 0:
            raise ValueError("total_contributions cannot be negative")
        if self.longest_streak < 0:
            raise ValueError("longest_streak cannot be negative")
        if self.current_streak < 0:
            raise ValueError("current_streak cannot be negative")

        # Validate contributions belong to this developer
        for contribution in self.contributions:
            if contribution.developer_id != self.developer_id:
                raise ValueError(
                    f"Contribution {contribution.date} belongs to different developer"
                )

    def get_contributions_for_repository(
        self, repository_id: str
    ) -> list[Contribution]:
        """Get all contributions for a specific repository."""
        return [c for c in self.contributions if c.repository_id == repository_id]

    def get_contributions_in_date_range(
        self, start_date: date, end_date: date
    ) -> list[Contribution]:
        """Get all contributions within a date range (inclusive)."""
        return [c for c in self.contributions if start_date <= c.date <= end_date]

    @property
    def is_active(self) -> bool:
        """Check if the developer is currently active (has recent contributions)."""
        if not self.last_contribution_date:
            return False
        return self.current_streak > 0

    def __eq__(self, other: object) -> bool:
        """Two developer profiles are equal if they have the same developer_id."""
        if not isinstance(other, DeveloperProfile):
            return False
        return self.developer_id == other.developer_id

    def __hash__(self) -> int:
        """Hash based on developer_id."""
        return hash(self.developer_id)
