"""Async GitHub API client using httpx.

This client provides:
- Async HTTP operations with httpx
- Automatic pagination handling via Link header
- ETag support for conditional requests
- Rate limit handling
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, AsyncIterator

import httpx

from github_stats.infrastructure.github.exceptions import (
    AuthenticationError,
    GitHubAPIError,
    NotFoundError,
    RateLimitError,
)
from github_stats.infrastructure.github.models import (
    CommitResponse,
    ContributorResponse,
    PullRequestResponse,
    RateLimitResponse,
    RepositoryResponse,
)


@dataclass
class GitHubClientConfig:
    """Configuration for the GitHub API client.

    Attributes:
        token: GitHub Personal Access Token for authentication
        base_url: Base URL for GitHub API (default: https://api.github.com)
        timeout: Request timeout in seconds (default: 30)
        per_page: Number of items per page for paginated requests (max: 100)
    """

    token: str | None = None
    base_url: str = "https://api.github.com"
    timeout: float = 30.0
    per_page: int = 100


class AsyncGitHubClient:
    """Async GitHub API client using httpx.

    This client handles:
    - Authentication with Personal Access Tokens
    - Automatic pagination
    - ETag caching support
    - Rate limit handling

    Example:
        >>> config = GitHubClientConfig(token="ghp_xxx")
        >>> async with AsyncGitHubClient(config) as client:
        ...     repo = await client.get_repository("owner", "repo")
        ...     async for commit in client.get_commits("owner", "repo"):
        ...         print(commit.sha)
    """

    def __init__(self, config: GitHubClientConfig) -> None:
        self.config = config
        self._client: httpx.AsyncClient | None = None
        self._rate_limit_remaining: int | None = None
        self._rate_limit_reset: int | None = None

    async def __aenter__(self) -> "AsyncGitHubClient":
        """Initialize the async HTTP client."""
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.config.token:
            headers["Authorization"] = f"token {self.config.token}"

        self._client = httpx.AsyncClient(
            base_url=self.config.base_url,
            headers=headers,
            timeout=httpx.Timeout(self.config.timeout),
        )
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None

    def _check_client(self) -> httpx.AsyncClient:
        """Ensure the client is initialized."""
        if not self._client:
            raise RuntimeError(
                "Client not initialized. Use 'async with' context manager."
            )
        return self._client

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        """Handle HTTP response and extract rate limit info."""
        # Update rate limit info from headers
        self._rate_limit_remaining = int(
            response.headers.get("X-RateLimit-Remaining", 0)
        )
        self._rate_limit_reset = int(response.headers.get("X-RateLimit-Reset", 0))

        if response.status_code == 401:
            raise AuthenticationError("Invalid or missing authentication token")
        if response.status_code == 403:
            if "rate limit" in response.text.lower():
                raise RateLimitError(
                    "Rate limit exceeded",
                    reset_timestamp=self._rate_limit_reset,
                    limit=int(response.headers.get("X-RateLimit-Limit", 60)),
                )
            raise AuthenticationError("Access forbidden")
        if response.status_code == 404:
            raise NotFoundError("Resource", response.url.path)
        if response.status_code >= 400:
            raise GitHubAPIError(response.text, status_code=response.status_code)

        return response.json()

    def _get_etag(self, response: httpx.Response) -> str | None:
        """Extract ETag from response headers."""
        return response.headers.get("ETag")

    def _parse_link_header(self, response: httpx.Response) -> dict[str, str]:
        """Parse Link header for pagination."""
        links: dict[str, str] = {}
        link_header = response.headers.get("Link")
        if not link_header:
            return links

        for part in link_header.split(","):
            part = part.strip()
            if ";" not in part:
                continue
            url_part, rel_part = part.split(";", 1)
            url = url_part.strip("<> ")
            rel = rel_part.strip().split("=")[1].strip('"')
            links[rel] = url
        return links

    async def get_repository(
        self, owner: str, repo: str, etag: str | None = None
    ) -> RepositoryResponse | None:
        """Get repository information.

        Args:
            owner: Repository owner
            repo: Repository name
            etag: Optional ETag for conditional request

        Returns:
            RepositoryResponse if found, None if Not Modified (304)

        Raises:
            NotFoundError: If repository doesn't exist
            RateLimitError: If rate limit is exceeded
        """
        client = self._check_client()
        headers: dict[str, str] = {}
        if etag:
            headers["If-None-Match"] = etag

        response = await client.get(f"/repos/{owner}/{repo}", headers=headers)

        if response.status_code == 304:
            return None

        data = self._handle_response(response)
        return RepositoryResponse(**data)

    async def get_commits(
        self,
        owner: str,
        repo: str,
        author: str | None = None,
        since: datetime | None = None,
        until: datetime | None = None,
        per_page: int | None = None,
    ) -> AsyncIterator[CommitResponse]:
        """Get commits from a repository with automatic pagination.

        Args:
            owner: Repository owner
            repo: Repository name
            author: Filter by author
            since: Filter commits after this date
            until: Filter commits before this date
            per_page: Items per page (default from config, max 100)

        Yields:
            CommitResponse objects
        """
        per_page = per_page or self.config.per_page
        client = self._check_client()
        params: dict[str, Any] = {"per_page": per_page}

        if author:
            params["author"] = author
        if since:
            params["since"] = since.isoformat()
        if until:
            params["until"] = until.isoformat()

        url = f"/repos/{owner}/{repo}/commits"
        while url:
            response = await client.get(url, params=params if "?" not in url else None)
            data = self._handle_response(response)

            for commit_data in data:
                yield CommitResponse(**commit_data)

            # Handle pagination via Link header
            links = self._parse_link_header(response)
            url = links.get("next")
            params = None  # Params are in the URL for next pages

    async def get_pull_requests(
        self,
        owner: str,
        repo: str,
        state: str = "all",
        sort: str = "created",
        direction: str = "desc",
        per_page: int | None = None,
    ) -> AsyncIterator[PullRequestResponse]:
        """Get pull requests from a repository with automatic pagination.

        Args:
            owner: Repository owner
            repo: Repository name
            state: Filter by state (open, closed, all)
            sort: Sort field (created, updated, popularity, long-running)
            direction: Sort direction (asc, desc)
            per_page: Items per page (default from config, max 100)

        Yields:
            PullRequestResponse objects
        """
        per_page = per_page or self.config.per_page
        client = self._check_client()
        params: dict[str, Any] = {
            "state": state,
            "sort": sort,
            "direction": direction,
            "per_page": per_page,
        }

        url = f"/repos/{owner}/{repo}/pulls"
        while url:
            response = await client.get(url, params=params if "?" not in url else None)
            data = self._handle_response(response)

            for pr_data in data:
                yield PullRequestResponse(**pr_data)

            links = self._parse_link_header(response)
            url = links.get("next")
            params = None

    async def get_languages(self, owner: str, repo: str) -> dict[str, int]:
        """Get programming languages for a repository.

        Args:
            owner: Repository owner
            repo: Repository name

        Returns:
            Dictionary mapping language name to bytes
        """
        client = self._check_client()
        response = await client.get(f"/repos/{owner}/{repo}/languages")
        return self._handle_response(response)

    async def get_contributors(
        self,
        owner: str,
        repo: str,
        per_page: int | None = None,
    ) -> AsyncIterator[ContributorResponse]:
        """Get contributors for a repository with automatic pagination.

        Args:
            owner: Repository owner
            repo: Repository name
            per_page: Items per page (default from config, max 100)

        Yields:
            ContributorResponse objects
        """
        per_page = per_page or self.config.per_page
        client = self._check_client()
        params: dict[str, Any] = {"per_page": per_page}

        url = f"/repos/{owner}/{repo}/contributors"
        while url:
            response = await client.get(url, params=params if "?" not in url else None)
            data = self._handle_response(response)

            for contributor_data in data:
                yield ContributorResponse(**contributor_data)

            links = self._parse_link_header(response)
            url = links.get("next")
            params = None

    async def get_rate_limit(self) -> RateLimitResponse:
        """Get current rate limit status.

        Returns:
            RateLimitResponse with current rate limit info
        """
        client = self._check_client()
        response = await client.get("/rate_limit")
        data = response.json()
        rate_data = data["rate"]
        self._rate_limit_remaining = rate_data["remaining"]
        self._rate_limit_reset = rate_data["reset"]
        return RateLimitResponse(**rate_data)

    async def get_user(self, username: str) -> dict[str, Any]:
        """Get user information.

        Args:
            username: GitHub username

        Returns:
            User data dictionary
        """
        client = self._check_client()
        response = await client.get(f"/users/{username}")
        return self._handle_response(response)

    @property
    def rate_limit_remaining(self) -> int | None:
        """Get remaining rate limit from last request."""
        return self._rate_limit_remaining

    @property
    def rate_limit_reset(self) -> int | None:
        """Get rate limit reset timestamp from last request."""
        return self._rate_limit_reset
