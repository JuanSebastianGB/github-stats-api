"""Pytest fixtures for github-stats tests.

This module provides reusable fixtures for testing all layers of the application.
"""

import asyncio
from datetime import date, datetime
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest

from github_stats.domain.entities.contribution import Contribution
from github_stats.domain.entities.developer_profile import DeveloperProfile
from github_stats.domain.entities.repository import Repository
from github_stats.domain.value_objects.commit_metrics import CommitCount, CommitDetails
from github_stats.domain.value_objects.language_stats import LanguagePercentages
from github_stats.domain.value_objects.pull_request import PRDetails, PRStatus


# ============================================================================
# Domain Fixtures - Value Objects
# ============================================================================


@pytest.fixture
def sample_language_percentages() -> LanguagePercentages:
    """Create a sample LanguagePercentages value object."""
    return LanguagePercentages(
        languages={
            "Python": 45.5,
            "TypeScript": 30.0,
            "Go": 15.0,
            "Rust": 9.5,
        }
    )


@pytest.fixture
def sample_commit_count() -> CommitCount:
    """Create a sample CommitCount value object."""
    return CommitCount(
        total=150,
        this_week=12,
        this_month=45,
        this_year=120,
    )


@pytest.fixture
def sample_commit_details() -> CommitDetails:
    """Create a sample CommitDetails value object."""
    return CommitDetails(
        sha="a" * 40,
        message="feat: Add new feature",
        author="testuser",
        authored_at=datetime(2024, 1, 15, 10, 30, 0),
        committed_at=datetime(2024, 1, 15, 10, 30, 0),
        additions=50,
        deletions=10,
    )


# ============================================================================
# Domain Fixtures - Entities
# ============================================================================


@pytest.fixture
def sample_contribution() -> Contribution:
    """Create a sample Contribution entity."""
    return Contribution(
        developer_id="user123",
        repository_id="owner/repo",
        date=date(2024, 1, 15),
        commit_count=CommitCount(total=1, this_week=1, this_month=1, this_year=1),
        lines_added=50,
        lines_deleted=10,
    )


@pytest.fixture
def sample_contributions() -> list[Contribution]:
    """Create a list of sample Contribution entities."""
    return [
        Contribution(
            developer_id="user123",
            repository_id="owner/repo1",
            date=date(2024, 1, 15),
            commit_count=CommitCount(total=1, this_week=1, this_month=1, this_year=1),
            lines_added=50,
            lines_deleted=10,
        ),
        Contribution(
            developer_id="user123",
            repository_id="owner/repo2",
            date=date(2024, 1, 16),
            commit_count=CommitCount(total=2, this_week=2, this_month=2, this_year=2),
            lines_added=100,
            lines_deleted=20,
        ),
        Contribution(
            developer_id="user123",
            repository_id="owner/repo1",
            date=date(2024, 1, 17),
            commit_count=CommitCount(total=3, this_week=3, this_month=3, this_year=3),
            lines_added=75,
            lines_deleted=5,
        ),
    ]


@pytest.fixture
def sample_repository() -> Repository:
    """Create a sample Repository entity."""
    return Repository(
        repository_id="owner/test-repo",
        name="test-repo",
        owner="owner",
        description="A test repository",
        is_private=False,
        is_fork=False,
        stars=100,
        forks=25,
        open_issues=5,
        language="Python",
        languages=LanguagePercentages(languages={"Python": 80.0, "Shell": 20.0}),
        default_branch="main",
        created_at=datetime(2023, 1, 1, 0, 0, 0),
        updated_at=datetime(2024, 1, 15, 0, 0, 0),
        pushed_at=datetime(2024, 1, 15, 12, 0, 0),
        total_prs=50,
        merged_prs=40,
        open_prs=5,
        closed_prs=5,
    )


@pytest.fixture
def sample_developer_profile() -> DeveloperProfile:
    """Create a sample DeveloperProfile entity."""
    return DeveloperProfile(
        developer_id="user123",
        username="testuser",
        contributions=(
            Contribution(
                developer_id="user123",
                repository_id="owner/repo1",
                date=date(2024, 1, 15),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo2",
                date=date(2024, 1, 16),
                commit_count=CommitCount(
                    total=2, this_week=2, this_month=2, this_year=2
                ),
            ),
        ),
        primary_language="Python",
        languages=LanguagePercentages(languages={"Python": 60.0, "TypeScript": 40.0}),
        total_contributions=10,
        longest_streak=5,
        current_streak=3,
        first_contribution_date=date(2023, 6, 1),
        last_contribution_date=date(2024, 1, 15),
    )


@pytest.fixture
def sample_pr_details() -> PRDetails:
    """Create a sample PRDetails value object."""
    return PRDetails(
        pr_number=123,
        title="Feature: Add new functionality",
        description="This PR adds new functionality",
        status=PRStatus.MERGED,
        author="testuser",
        created_at=datetime(2024, 1, 10, 10, 0, 0),
        updated_at=datetime(2024, 1, 15, 14, 0, 0),
        merged_at=datetime(2024, 1, 15, 14, 0, 0),
        closed_at=None,
        additions=100,
        deletions=20,
        changed_files=5,
        commits_count=3,
        review_comments=2,
        is_draft=False,
        labels=["enhancement", "needs-review"],
    )


# ============================================================================
# Infrastructure Fixtures - GitHub API Mock Data
# ============================================================================


@pytest.fixture
def mock_github_user_response() -> dict[str, Any]:
    """Mock GitHub API user response."""
    return {
        "login": "testuser",
        "id": 12345,
        "avatar_url": "https://avatars.githubusercontent.com/u/12345?v=4",
        "html_url": "https://github.com/testuser",
        "name": "Test User",
        "company": "Test Corp",
        "blog": "https://testuser.dev",
        "location": "Test City",
        "email": "testuser@example.com",
        "bio": "Test bio",
        "public_repos": 10,
        "public_gists": 5,
        "followers": 100,
        "following": 50,
        "created_at": "2020-01-01T00:00:00Z",
        "updated_at": "2024-01-15T00:00:00Z",
    }


@pytest.fixture
def mock_github_repo_response() -> dict[str, Any]:
    """Mock GitHub API repository response."""
    return {
        "id": 123456,
        "name": "test-repo",
        "full_name": "owner/test-repo",
        "owner": {
            "login": "owner",
            "id": 111,
            "avatar_url": "https://avatars.githubusercontent.com/u/111?v=4",
        },
        "private": False,
        "fork": False,
        "description": "A test repository",
        "stargazers_count": 100,
        "forks_count": 25,
        "open_issues_count": 5,
        "language": "Python",
        "default_branch": "main",
        "created_at": "2023-01-01T00:00:00Z",
        "updated_at": "2024-01-15T00:00:00Z",
        "pushed_at": "2024-01-15T12:00:00Z",
    }


@pytest.fixture
def mock_github_commits_response() -> list[dict[str, Any]]:
    """Mock GitHub API commits response."""
    return [
        {
            "sha": "abc123def456",
            "node_id": "MDY6Q29tbWl0MTIzNDU2",
            "commit": {
                "message": "feat: Add new feature\n\nThis is a commit message",
                "author": {
                    "name": "Test User",
                    "email": "test@example.com",
                    "date": "2024-01-15T10:30:00Z",
                },
                "committer": {
                    "name": "GitHub",
                    "email": "noreply@github.com",
                    "date": "2024-01-15T10:30:00Z",
                },
            },
            "author": {
                "login": "testuser",
                "id": 12345,
                "avatar_url": "https://avatars.githubusercontent.com/u/12345?v=4",
            },
            "stats": {
                "additions": 50,
                "deletions": 10,
                "total": 60,
            },
        },
        {
            "sha": "def456ghi789",
            "node_id": "MDY6Q29tbWl0NDU2Nzg5",
            "commit": {
                "message": "fix: Bug fix",
                "author": {
                    "name": "Test User",
                    "email": "test@example.com",
                    "date": "2024-01-14T09:00:00Z",
                },
                "committer": {
                    "name": "GitHub",
                    "email": "noreply@github.com",
                    "date": "2024-01-14T09:00:00Z",
                },
            },
            "author": {
                "login": "testuser",
                "id": 12345,
            },
            "stats": {
                "additions": 20,
                "deletions": 5,
                "total": 25,
            },
        },
    ]


@pytest.fixture
def mock_github_prs_response() -> list[dict[str, Any]]:
    """Mock GitHub API pull requests response."""
    return [
        {
            "id": 1234567,
            "number": 123,
            "title": "Feature: Add new functionality",
            "state": "closed",
            "user": {
                "login": "testuser",
                "id": 12345,
            },
            "body": "This PR adds new functionality",
            "created_at": "2024-01-10T10:00:00Z",
            "updated_at": "2024-01-15T14:00:00Z",
            "closed_at": "2024-01-15T14:00:00Z",
            "merged_at": "2024-01-15T14:00:00Z",
            "merge_commit_sha": "abc123def456",
            "additions": 100,
            "deletions": 20,
            "changed_files": 5,
            "commits": 3,
            "comments": 2,
            "draft": False,
            "labels": [
                {"name": "enhancement"},
                {"name": "needs-review"},
            ],
        },
        {
            "id": 1234568,
            "number": 124,
            "title": "Bug: Fix issue",
            "state": "open",
            "user": {
                "login": "testuser",
                "id": 12345,
            },
            "body": "This PR fixes a bug",
            "created_at": "2024-01-14T10:00:00Z",
            "updated_at": "2024-01-14T10:00:00Z",
            "closed_at": None,
            "merged_at": None,
            "additions": 30,
            "deletions": 10,
            "changed_files": 2,
            "commits": 1,
            "comments": 0,
            "draft": False,
            "labels": [],
        },
    ]


@pytest.fixture
def mock_github_languages_response() -> dict[str, int]:
    """Mock GitHub API languages response."""
    return {
        "Python": 50000,
        "TypeScript": 30000,
        "Shell": 10000,
    }


@pytest.fixture
def mock_github_rate_limit_response() -> dict[str, Any]:
    """Mock GitHub API rate limit response."""
    return {
        "resources": {
            "core": {
                "limit": 5000,
                "remaining": 4999,
                "reset": 1705334400,
                "used": 1,
            },
            "search": {
                "limit": 30,
                "remaining": 30,
                "reset": 1705334400,
                "used": 0,
            },
        },
        "rate": {
            "limit": 5000,
            "remaining": 4999,
            "reset": 1705334400,
            "used": 1,
        },
    }


# ============================================================================
# Infrastructure Fixtures - Cache
# ============================================================================


@pytest.fixture
async def memory_cache():
    """Create a MemoryCache instance for testing."""
    from github_stats.infrastructure.cache.memory_cache import MemoryCache

    cache = MemoryCache(default_ttl=60, max_size=100)
    yield cache
    await cache.clear()


# ============================================================================
# Application Fixtures - Use Cases
# ============================================================================


@pytest.fixture
def mock_github_client():
    """Create a mock GitHub client."""
    client = AsyncMock()
    client.get_user = AsyncMock(
        return_value={
            "login": "testuser",
            "id": 12345,
            "avatar_url": "https://avatars.githubusercontent.com/u/12345?v=4",
        }
    )
    client.get_repository = AsyncMock(return_value=None)
    client.get_commits = AsyncMock(return_value=iter([]))
    client.get_pull_requests = AsyncMock(return_value=iter([]))
    client.get_languages = AsyncMock(return_value={})
    client.get_rate_limit = AsyncMock(return_value=MagicMock())
    client.rate_limit_remaining = 5000
    client.rate_limit_reset = 1705334400
    return client


# ============================================================================
# Presentation Fixtures - FastAPI TestClient
# ============================================================================


@pytest.fixture
def test_app():
    """Create a FastAPI app for testing."""
    from github_stats.main import app

    return app


@pytest.fixture
def test_client(test_app):
    """Create a TestClient for the FastAPI app."""
    from fastapi.testclient import TestClient

    return TestClient(test_app)


# ============================================================================
# Helper Fixtures
# ============================================================================


@pytest.fixture
def sample_dates() -> list[date]:
    """Create a list of sample dates for testing."""
    return [
        date(2024, 1, 10),
        date(2024, 1, 11),
        date(2024, 1, 12),
        date(2024, 1, 15),
        date(2024, 1, 16),
        date(2024, 1, 20),
    ]


@pytest.fixture
def event_loop():
    """Create an instance of the default event loop for each test case."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()
