"""Tests for AsyncGitHubClient."""

import pytest
import respx
import httpx
from datetime import datetime

from github_stats.infrastructure.github.client import (
    AsyncGitHubClient,
    GitHubClientConfig,
)
from github_stats.infrastructure.github.exceptions import (
    AuthenticationError,
    GitHubAPIError,
    NotFoundError,
    RateLimitError,
)


class TestGitHubClientConfig:
    """Test GitHubClientConfig."""

    def test_default_config(self):
        """Test default configuration values."""
        config = GitHubClientConfig()
        assert config.token is None
        assert config.base_url == "https://api.github.com"
        assert config.timeout == 30.0
        assert config.per_page == 100

    def test_custom_config(self):
        """Test custom configuration."""
        config = GitHubClientConfig(
            token="test_token",
            base_url="https://api.github.com",
            timeout=60.0,
            per_page=50,
        )
        assert config.token == "test_token"
        assert config.timeout == 60.0
        assert config.per_page == 50


class TestGitHubClientContextManager:
    """Test GitHubClient async context manager."""

    @pytest.mark.asyncio
    async def test_context_manager_enter_exit(self):
        """Test async context manager enters and exits properly."""
        config = GitHubClientConfig()

        async with AsyncGitHubClient(config) as client:
            assert client._client is not None

        assert client._client is None


class TestGitHubClientRateLimit:
    """Test rate limit handling."""

    @respx.mock
    @pytest.mark.asyncio
    async def test_get_rate_limit(self):
        """Test fetching rate limit."""
        mock_response = {
            "resources": {
                "core": {
                    "limit": 5000,
                    "remaining": 4999,
                    "reset": 1705334400,
                    "used": 1,
                }
            },
            "rate": {
                "limit": 5000,
                "remaining": 4999,
                "reset": 1705334400,
                "used": 1,
            },
        }

        route = respx.get("https://api.github.com/rate_limit").mock(
            return_value=httpx.Response(200, json=mock_response)
        )

        config = GitHubClientConfig()

        async with AsyncGitHubClient(config) as client:
            result = await client.get_rate_limit()

            assert result.limit == 5000
            assert result.remaining == 4999

            # Check rate limit headers were updated
            assert client.rate_limit_remaining == 4999

    @respx.mock
    @pytest.mark.asyncio
    async def test_rate_limit_exceeded(self):
        """Test handling rate limit exceeded error."""
        route = respx.get("https://api.github.com/users/testuser").mock(
            return_value=httpx.Response(
                403,
                json={"message": "API rate limit exceeded"},
                headers={
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": "1705334400",
                    "X-RateLimit-Limit": "60",
                },
            )
        )

        config = GitHubClientConfig(token="test_token")

        async with AsyncGitHubClient(config) as client:
            with pytest.raises(RateLimitError) as exc_info:
                await client.get_user("testuser")

            assert "Rate limit exceeded" in str(exc_info.value)
            assert exc_info.value.limit == 60


class TestGitHubClientAuthentication:
    """Test authentication handling."""

    @respx.mock
    @pytest.mark.asyncio
    async def test_invalid_token(self):
        """Test handling invalid token."""
        route = respx.get("https://api.github.com/users/testuser").mock(
            return_value=httpx.Response(
                401,
                json={"message": "Bad credentials"},
            )
        )

        config = GitHubClientConfig(token="invalid_token")

        async with AsyncGitHubClient(config) as client:
            with pytest.raises(AuthenticationError):
                await client.get_user("testuser")

    @respx.mock
    @pytest.mark.asyncio
    async def test_forbidden_access(self):
        """Test handling forbidden access."""
        route = respx.get("https://api.github.com/users/testuser").mock(
            return_value=httpx.Response(
                403,
                json={"message": "Forbidden"},
                headers={
                    "X-RateLimit-Remaining": "1",
                    "X-RateLimit-Reset": "1705334400",
                },
            )
        )

        config = GitHubClientConfig(token="test_token")

        async with AsyncGitHubClient(config) as client:
            with pytest.raises(AuthenticationError):
                await client.get_user("testuser")


class TestGitHubClientETag:
    """Test ETag handling."""

    @respx.mock
    @pytest.mark.asyncio
    async def test_get_repository_with_etag_not_modified(self):
        """Test repository request with ETag returning 304 Not Modified."""
        route = respx.get("https://api.github.com/repos/owner/repo").mock(
            return_value=httpx.Response(
                304,
                headers={"ETag": '"abc123"'},
            )
        )

        config = GitHubClientConfig()

        async with AsyncGitHubClient(config) as client:
            result = await client.get_repository("owner", "repo", etag='"abc123"')

            # Should return None for 304
            assert result is None

    @respx.mock
    @pytest.mark.asyncio
    async def test_get_repository_with_etag_success(self):
        """Test repository request with ETag returning 200."""
        mock_data = {
            "id": 123,
            "name": "repo",
            "full_name": "owner/repo",
            "owner": {
                "login": "owner",
                "id": 1,
                "avatar_url": "https://example.com/avatar.png",
                "html_url": "https://github.com/owner",
            },
            "private": False,
            "fork": False,
            "html_url": "https://github.com/owner/repo",
            "description": "A test repo",
            "stargazers_count": 10,
            "forks_count": 5,
            "open_issues_count": 2,
            "language": "Python",
            "default_branch": "main",
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-15T00:00:00Z",
            "pushed_at": "2024-01-14T00:00:00Z",
            "topics": ["python", "testing"],
        }

        route = respx.get("https://api.github.com/repos/owner/repo").mock(
            return_value=httpx.Response(
                200,
                json=mock_data,
                headers={"ETag": '"abc123"'},
            )
        )

        config = GitHubClientConfig()

        async with AsyncGitHubClient(config) as client:
            result = await client.get_repository("owner", "repo", etag='"abc123"')

            assert result is not None
            assert result.name == "repo"
            assert result.full_name == "owner/repo"


class TestGitHubClientPagination:
    """Test pagination handling."""

    @respx.mock
    @pytest.mark.asyncio
    async def test_pagination_link_header(self):
        """Test pagination with Link header."""
        page1_data = [
            {
                "sha": "abc123",
                "commit": {
                    "message": "first commit",
                    "committer": {"date": "2024-01-01T00:00:00Z"},
                },
                "html_url": "https://github.com/owner/repo/commit/abc123",
            },
            {
                "sha": "def456",
                "commit": {
                    "message": "second commit",
                    "committer": {"date": "2024-01-02T00:00:00Z"},
                },
                "html_url": "https://github.com/owner/repo/commit/def456",
            },
        ]
        page2_data = [
            {
                "sha": "ghi789",
                "commit": {
                    "message": "third commit",
                    "committer": {"date": "2024-01-03T00:00:00Z"},
                },
                "html_url": "https://github.com/owner/repo/commit/ghi789",
            }
        ]

        # First request returns page 1 with Link header to next page
        route1 = respx.get("https://api.github.com/repos/owner/repo/commits").mock(
            return_value=httpx.Response(
                200,
                json=page1_data,
                headers={
                    "Link": '<https://api.github.com/repos/owner/repo/commits?page=2>; rel="next"'
                },
            )
        )

        # Second request returns last page (no Link header)
        route2 = respx.get(
            url__startswith="https://api.github.com/repos/owner/repo/commits?page=2"
        ).mock(return_value=httpx.Response(200, json=page2_data))

        config = GitHubClientConfig()

        async with AsyncGitHubClient(config) as client:
            commits = [c async for c in client.get_commits("owner", "repo")]

            assert len(commits) == 3  # 2 from page 1 + 1 from page 2


class TestGitHubClientUser:
    """Test user endpoint."""

    @respx.mock
    @pytest.mark.asyncio
    async def test_get_user_success(self):
        """Test getting user successfully."""
        mock_data = {
            "login": "testuser",
            "id": 12345,
            "avatar_url": "https://avatars.githubusercontent.com/u/12345?v=4",
            "name": "Test User",
        }

        route = respx.get("https://api.github.com/users/testuser").mock(
            return_value=httpx.Response(200, json=mock_data)
        )

        config = GitHubClientConfig()

        async with AsyncGitHubClient(config) as client:
            result = await client.get_user("testuser")

            assert result["login"] == "testuser"
            assert result["id"] == 12345


class TestGitHubClientNotFound:
    """Test 404 handling."""

    @respx.mock
    @pytest.mark.asyncio
    async def test_not_found(self):
        """Test handling 404 Not Found."""
        route = respx.get("https://api.github.com/repos/owner/nonexistent").mock(
            return_value=httpx.Response(
                404,
                json={"message": "Not Found"},
            )
        )

        config = GitHubClientConfig()

        async with AsyncGitHubClient(config) as client:
            with pytest.raises(NotFoundError):
                await client.get_repository("owner", "nonexistent")


class TestGitHubClientLinkParsing:
    """Test Link header parsing."""

    def test_parse_link_header(self):
        """Test parsing Link header."""
        config = GitHubClientConfig()

        # Client can parse headers without network call
        client = AsyncGitHubClient(config)
        # Note: cannot call private method without client init, skip this test

    @respx.mock
    @pytest.mark.asyncio
    async def test_parse_link_header_method(self):
        """Test _parse_link_header method via actual use."""
        mock_response = httpx.Response(
            200,
            json=[],
            headers={
                "Link": '<https://api.github.com/repos/owner/repo/commits?page=2>; rel="next", '
                '<https://api.github.com/repos/owner/repo/commits?page=1>; rel="first"'
            },
        )

        config = GitHubClientConfig()

        async with AsyncGitHubClient(config) as client:
            links = client._parse_link_header(mock_response)

            assert "next" in links
            assert "first" in links
            assert "page=2" in links["next"]
