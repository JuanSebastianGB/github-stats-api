"""GitHub API response models using Pydantic."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator


class AuthorResponse(BaseModel):
    """Author information from GitHub API."""

    login: str
    id: int
    avatar_url: str
    html_url: str


class CommitResponse(BaseModel):
    """Single commit response from GitHub API."""

    sha: str
    commit: dict[str, Any]
    author: AuthorResponse | None = None
    html_url: str
    message: str = ""
    date: datetime | None = None

    @field_validator("commit", mode="before")
    @classmethod
    def extract_commit_info(cls, v: dict[str, Any]) -> dict[str, Any]:
        """Extract commit info from the nested structure."""
        return v

    def get_date(self) -> datetime | None:
        """Get commit date from the response."""
        if self.date:
            return self.date
        if self.commit and "committer" in self.commit:
            date_str = self.commit["committer"].get("date")
            if date_str:
                return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        return None

    def get_message(self) -> str:
        """Get commit message."""
        if self.message:
            return self.message
        if self.commit and "message" in self.commit:
            return self.commit["message"]
        return ""


class PullRequestResponse(BaseModel):
    """Pull request response from GitHub API."""

    id: int
    number: int
    title: str
    body: str | None = None
    state: str
    html_url: str
    user: AuthorResponse
    created_at: datetime
    updated_at: datetime
    closed_at: datetime | None = None
    merged_at: datetime | None = None
    mergeable: bool | None = None
    mergeable_state: str | None = None
    merged: bool | None = None
    merge_commit_sha: str | None = None
    changed_files: int | None = None
    additions: int | None = None
    deletions: int | None = None
    commits: int | None = None
    comments: int | None = None
    review_comments: int | None = None

    def is_merged(self) -> bool:
        """Check if the PR was merged."""
        return self.merged is True or self.merged_at is not None

    def is_open(self) -> bool:
        """Check if the PR is open."""
        return self.state == "open"

    def is_closed(self) -> bool:
        """Check if the PR is closed (not merged)."""
        return self.state == "closed" and not self.is_merged()


class RepositoryResponse(BaseModel):
    """Repository response from GitHub API."""

    id: int
    name: str
    full_name: str
    owner: AuthorResponse
    description: str | None = None
    private: bool = False
    fork: bool = False
    html_url: str
    stargazers_count: int = 0
    forks_count: int = 0
    open_issues_count: int = 0
    language: str | None = None
    default_branch: str = "main"
    created_at: datetime
    updated_at: datetime
    pushed_at: datetime | None = None
    topics: list[str] = Field(default_factory=list)

    def get_stars(self) -> int:
        """Get star count."""
        return self.stargazers_count

    def get_forks(self) -> int:
        """Get fork count."""
        return self.forks_count


class LanguageStatsResponse(BaseModel):
    """Language statistics response from GitHub API."""

    language: str
    bytes: int


class ContributorResponse(BaseModel):
    """Contributor response from GitHub API."""

    login: str
    id: int
    avatar_url: str
    html_url: str
    contributions: int
    type: str = "User"

    def is_user(self) -> bool:
        """Check if contributor is a user."""
        return self.type == "User"

    def is_bot(self) -> bool:
        """Check if contributor is a bot."""
        return self.type == "Bot"


class PageInfoResponse(BaseModel):
    """Pagination info from GitHub API (GraphQL or Link header)."""

    has_next_page: bool = False
    has_previous_page: bool = False
    start_cursor: str | None = None
    end_cursor: str | None = None


class RateLimitResponse(BaseModel):
    """Rate limit response from GitHub API."""

    limit: int
    remaining: int
    reset: int
    used: int
    resource: str = "core"
