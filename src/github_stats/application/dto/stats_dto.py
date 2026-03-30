"""Data Transfer Objects for GitHub Stats API."""

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional


@dataclass(frozen=True)
class DeveloperStatsDTO:
    """DTO for developer statistics.

    This is the data transfer object that gets returned from use cases
    and serialized in the presentation layer.
    """

    developer_id: str
    username: str
    total_contributions: int
    current_streak: int
    longest_streak: int
    first_contribution_date: Optional[date] = None
    last_contribution_date: Optional[date] = None
    primary_language: Optional[str] = None
    languages: dict[str, float] = field(default_factory=dict)
    contributions_by_repo: dict[str, int] = field(default_factory=dict)
    contribution_dates: list[date] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert DTO to dictionary for JSON serialization."""
        return {
            "developer_id": self.developer_id,
            "username": self.username,
            "total_contributions": self.total_contributions,
            "current_streak": self.current_streak,
            "longest_streak": self.longest_streak,
            "first_contribution_date": self.first_contribution_date.isoformat()
            if self.first_contribution_date
            else None,
            "last_contribution_date": self.last_contribution_date.isoformat()
            if self.last_contribution_date
            else None,
            "primary_language": self.primary_language,
            "languages": self.languages,
            "contributions_by_repo": self.contributions_by_repo,
            "contribution_dates": [d.isoformat() for d in self.contribution_dates],
        }


@dataclass(frozen=True)
class RepositoryStatsDTO:
    """DTO for repository statistics."""

    repository_id: str
    name: str
    owner: str
    description: Optional[str] = None
    is_private: bool = False
    is_fork: bool = False
    stars: int = 0
    forks: int = 0
    open_issues: int = 0
    language: Optional[str] = None
    languages: dict[str, float] = field(default_factory=dict)
    total_prs: int = 0
    merged_prs: int = 0
    open_prs: int = 0
    closed_prs: int = 0
    merge_rate: float = 0.0
    url: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    pushed_at: Optional[datetime] = None

    def to_dict(self) -> dict:
        """Convert DTO to dictionary for JSON serialization."""
        return {
            "repository_id": self.repository_id,
            "name": self.name,
            "owner": self.owner,
            "description": self.description,
            "is_private": self.is_private,
            "is_fork": self.is_fork,
            "stars": self.stars,
            "forks": self.forks,
            "open_issues": self.open_issues,
            "language": self.language,
            "languages": self.languages,
            "total_prs": self.total_prs,
            "merged_prs": self.merged_prs,
            "open_prs": self.open_prs,
            "closed_prs": self.closed_prs,
            "merge_rate": self.merge_rate,
            "url": self.url,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "pushed_at": self.pushed_at.isoformat() if self.pushed_at else None,
        }


@dataclass(frozen=True)
class VisualizationDataDTO:
    """DTO for visualization data.

    Contains pre-calculated data for generating charts.
    """

    chart_type: str
    title: str
    data: dict
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert DTO to dictionary."""
        return {
            "chart_type": self.chart_type,
            "title": self.title,
            "data": self.data,
            "metadata": self.metadata,
        }
