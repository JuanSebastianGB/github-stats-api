"""Contribution entity - represents a contribution made by a developer."""

from dataclasses import dataclass
from datetime import date
from typing import Optional

from github_stats.domain.value_objects.commit_metrics import CommitCount, CommitDetails


@dataclass(frozen=True)
class Contribution:
    """Represents a contribution made by a developer to a repository.

    A contribution is uniquely identified by the combination of:
    - developer_id: The unique identifier of the developer
    - repository_id: The unique identifier of the repository
    - date: The date of the contribution

    This entity is immutable to ensure data integrity.
    """

    developer_id: str
    repository_id: str
    date: date
    commit_count: CommitCount
    commit_details: Optional[CommitDetails] = None
    lines_added: int = 0
    lines_deleted: int = 0
    pr_merged: bool = False

    def __post_init__(self) -> None:
        """Validate the contribution data after initialization."""
        if not self.developer_id:
            raise ValueError("developer_id cannot be empty")
        if not self.repository_id:
            raise ValueError("repository_id cannot be empty")
        if self.lines_added < 0:
            raise ValueError("lines_added cannot be negative")
        if self.lines_deleted < 0:
            raise ValueError("lines_deleted cannot be negative")

    @property
    def net_lines_changed(self) -> int:
        """Calculate net lines changed (additions - deletions)."""
        return self.lines_added - self.lines_deleted

    def __eq__(self, other: object) -> bool:
        """Two contributions are equal if they have the same identity."""
        if not isinstance(other, Contribution):
            return False
        return (
            self.developer_id == other.developer_id
            and self.repository_id == other.repository_id
            and self.date == other.date
        )

    def __hash__(self) -> int:
        """Hash based on identity fields."""
        return hash((self.developer_id, self.repository_id, self.date))
