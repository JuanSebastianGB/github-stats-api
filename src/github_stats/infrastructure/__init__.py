"""Infrastructure layer for GitHub Stats Dashboard.

This module provides:
- GitHub API client (async with httpx)
- Cache layer with ETag and TTL support
- Data processing with pandas
"""

from github_stats.infrastructure.github import AsyncGitHubClient
from github_stats.infrastructure.cache import MemoryCache
from github_stats.infrastructure.processing import PandasProcessor

__all__ = [
    "AsyncGitHubClient",
    "MemoryCache",
    "PandasProcessor",
]
