"""Repository entity - represents a GitHub repository."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from github_stats.domain.value_objects.language_stats import LanguagePercentages
from github_stats.domain.value_objects.pull_request import PRStatus


@dataclass(frozen=True)
class Repository:
    """Represents a GitHub repository.

    A repository is uniquely identified by its repository_id (full_name like "owner/repo").

    This entity tracks:
    - Basic repository information
    - Programming languages used
    - Pull request statistics
    - Activity metrics
    """

    repository_id: str  # e.g., "owner/repo"
    name: str
    owner: str
    description: Optional[str] = None
    is_private: bool = False
    is_fork: bool = False
    stars: int = 0
    forks: int = 0
    open_issues: int = 0
    language: Optional[str] = None
    languages: LanguagePercentages = field(default_factory=LanguagePercentages.empty)
    default_branch: str = "main"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    pushed_at: Optional[datetime] = None
    total_prs: int = 0
    merged_prs: int = 0
    open_prs: int = 0
    closed_prs: int = 0

    def __post_init__(self) -> None:
        """Validate repository data after initialization."""
        if not self.repository_id:
            raise ValueError("repository_id cannot be empty")
        if not self.name:
            raise ValueError("name cannot be empty")
        if not self.owner:
            raise ValueError("owner cannot be empty")
        if self.stars < 0:
            raise ValueError("stars cannot be negative")
        if self.forks < 0:
            raise ValueError("forks cannot be negative")
        if self.open_issues < 0:
            raise ValueError("open_issues cannot be negative")

        # Validate PR counts are consistent
        if self.total_prs < 0:
            raise ValueError("total_prs cannot be negative")
        if self.merged_prs < 0:
            raise ValueError("merged_prs cannot be negative")
        if self.open_prs < 0:
            raise ValueError("open_prs cannot be negative")
        if self.closed_prs < 0:
            raise ValueError("closed_prs cannot be negative")

    @property
    def full_name(self) -> str:
        """Return the full repository name (owner/name)."""
        return self.repository_id

    @property
    def merge_rate(self) -> float:
        """Calculate the PR merge rate as a percentage."""
        if self.total_prs == 0:
            return 0.0
        return (self.merged_prs / self.total_prs) * 100

    @property
    def url(self) -> str:
        """Generate the GitHub URL for this repository."""
        return f"https://github.com/{self.repository_id}"

    def get_pr_status_count(self, status: PRStatus) -> int:
        """Get the count of PRs with a specific status."""
        if status == PRStatus.MERGED:
            return self.merged_prs
        elif status == PRStatus.OPEN:
            return self.open_prs
        elif status == PRStatus.CLOSED:
            return self.closed_prs
        return 0

    def __eq__(self, other: object) -> bool:
        """Two repositories are equal if they have the same repository_id."""
        if not isinstance(other, Repository):
            return False
        return self.repository_id == other.repository_id

    def __hash__(self) -> int:
        """Hash based on repository_id."""
        return hash(self.repository_id)
