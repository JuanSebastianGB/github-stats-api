"""GitHub Stats Dashboard - Domain and Infrastructure Layers."""

from github_stats.domain.entities import Contribution, DeveloperProfile, Repository
from github_stats.domain.value_objects import (
    CommitCount,
    CommitDetails,
    LanguagePercentages,
    PRDetails,
    PRStatus,
)
from github_stats.domain.events import LanguageChangedEvent, MilestoneEvent
from github_stats.domain.services import StreakCalculator

# Infrastructure layer
from github_stats.infrastructure.github import (
    AsyncGitHubClient,
    GitHubAPIError,
    RateLimitError,
    NotFoundError,
    AuthenticationError,
)
from github_stats.infrastructure.cache import MemoryCache
from github_stats.infrastructure.processing import PandasProcessor

__all__ = [
    # Domain
    "Contribution",
    "DeveloperProfile",
    "Repository",
    "CommitCount",
    "CommitDetails",
    "LanguagePercentages",
    "PRDetails",
    "PRStatus",
    "LanguageChangedEvent",
    "MilestoneEvent",
    "StreakCalculator",
    # Infrastructure
    "AsyncGitHubClient",
    "GitHubAPIError",
    "RateLimitError",
    "NotFoundError",
    "AuthenticationError",
    "MemoryCache",
    "PandasProcessor",
]
