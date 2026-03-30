"""Tests for Repository entity."""

import pytest
from datetime import datetime
from dataclasses import FrozenInstanceError

from github_stats.domain.entities.repository import Repository
from github_stats.domain.value_objects.language_stats import LanguagePercentages
from github_stats.domain.value_objects.pull_request import PRStatus


class TestRepositoryValidation:
    """Test validation of Repository entity."""

    def test_valid_repository(self):
        """Test creating a valid Repository."""
        repo = Repository(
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
            created_at=datetime(2023, 1, 1),
            updated_at=datetime(2024, 1, 15),
            pushed_at=datetime(2024, 1, 15),
            total_prs=50,
            merged_prs=40,
            open_prs=5,
            closed_prs=5,
        )
        assert repo.repository_id == "owner/test-repo"
        assert repo.name == "test-repo"
        assert repo.stars == 100

    def test_invalid_empty_repository_id(self):
        """Test that empty repository_id raises error."""
        with pytest.raises(ValueError) as exc_info:
            Repository(
                repository_id="",
                name="test-repo",
                owner="owner",
            )
        assert "repository_id cannot be empty" in str(exc_info.value)

    def test_invalid_empty_name(self):
        """Test that empty name raises error."""
        with pytest.raises(ValueError) as exc_info:
            Repository(
                repository_id="owner/test-repo",
                name="",
                owner="owner",
            )
        assert "name cannot be empty" in str(exc_info.value)

    def test_invalid_empty_owner(self):
        """Test that empty owner raises error."""
        with pytest.raises(ValueError) as exc_info:
            Repository(
                repository_id="owner/test-repo",
                name="test-repo",
                owner="",
            )
        assert "owner cannot be empty" in str(exc_info.value)

    def test_invalid_negative_stars(self):
        """Test that negative stars raises error."""
        with pytest.raises(ValueError) as exc_info:
            Repository(
                repository_id="owner/test-repo",
                name="test-repo",
                owner="owner",
                stars=-1,
            )
        assert "stars cannot be negative" in str(exc_info.value)

    def test_invalid_negative_forks(self):
        """Test that negative forks raises error."""
        with pytest.raises(ValueError) as exc_info:
            Repository(
                repository_id="owner/test-repo",
                name="test-repo",
                owner="owner",
                forks=-1,
            )
        assert "forks cannot be negative" in str(exc_info.value)

    def test_invalid_negative_open_issues(self):
        """Test that negative open_issues raises error."""
        with pytest.raises(ValueError) as exc_info:
            Repository(
                repository_id="owner/test-repo",
                name="test-repo",
                owner="owner",
                open_issues=-1,
            )
        assert "open_issues cannot be negative" in str(exc_info.value)

    def test_invalid_negative_total_prs(self):
        """Test that negative total_prs raises error."""
        with pytest.raises(ValueError) as exc_info:
            Repository(
                repository_id="owner/test-repo",
                name="test-repo",
                owner="owner",
                total_prs=-1,
            )
        assert "total_prs cannot be negative" in str(exc_info.value)

    def test_default_values(self):
        """Test default values for optional fields."""
        repo = Repository(
            repository_id="owner/test-repo",
            name="test-repo",
            owner="owner",
        )
        assert repo.description is None
        assert repo.is_private is False
        assert repo.is_fork is False
        assert repo.stars == 0
        assert repo.forks == 0
        assert repo.open_issues == 0
        assert repo.language is None
        assert repo.default_branch == "main"
        assert repo.created_at is None
        assert repo.updated_at is None
        assert repo.pushed_at is None
        assert repo.total_prs == 0
        assert repo.merged_prs == 0
        assert repo.open_prs == 0
        assert repo.closed_prs == 0


class TestRepositoryProperties:
    """Test computed properties of Repository."""

    def test_full_name(self):
        """Test full_name property."""
        repo = Repository(
            repository_id="owner/test-repo",
            name="test-repo",
            owner="owner",
        )
        assert repo.full_name == "owner/test-repo"

    def test_merge_rate_zero(self):
        """Test merge_rate when no PRs."""
        repo = Repository(
            repository_id="owner/test-repo",
            name="test-repo",
            owner="owner",
            total_prs=0,
            merged_prs=0,
        )
        assert repo.merge_rate == 0.0

    def test_merge_rate_with_prs(self):
        """Test merge_rate with PRs."""
        repo = Repository(
            repository_id="owner/test-repo",
            name="test-repo",
            owner="owner",
            total_prs=100,
            merged_prs=80,
        )
        assert repo.merge_rate == 80.0

    def test_url(self):
        """Test url property."""
        repo = Repository(
            repository_id="owner/test-repo",
            name="test-repo",
            owner="owner",
        )
        assert repo.url == "https://github.com/owner/test-repo"

    def test_get_pr_status_count_merged(self):
        """Test get_pr_status_count for merged PRs."""
        repo = Repository(
            repository_id="owner/test-repo",
            name="test-repo",
            owner="owner",
            merged_prs=40,
        )
        assert repo.get_pr_status_count(PRStatus.MERGED) == 40

    def test_get_pr_status_count_open(self):
        """Test get_pr_status_count for open PRs."""
        repo = Repository(
            repository_id="owner/test-repo",
            name="test-repo",
            owner="owner",
            open_prs=5,
        )
        assert repo.get_pr_status_count(PRStatus.OPEN) == 5

    def test_get_pr_status_count_closed(self):
        """Test get_pr_status_count for closed PRs."""
        repo = Repository(
            repository_id="owner/test-repo",
            name="test-repo",
            owner="owner",
            closed_prs=10,
        )
        assert repo.get_pr_status_count(PRStatus.CLOSED) == 10

    def test_get_pr_status_count_draft(self):
        """Test get_pr_status_count for draft (returns 0)."""
        repo = Repository(
            repository_id="owner/test-repo",
            name="test-repo",
            owner="owner",
        )
        assert repo.get_pr_status_count(PRStatus.DRAFT) == 0


class TestRepositoryEquality:
    """Test equality of Repository entities."""

    def test_equality(self):
        """Test equality based on repository_id."""
        repo1 = Repository(
            repository_id="owner/test-repo",
            name="test-repo",
            owner="owner",
            stars=100,
        )
        repo2 = Repository(
            repository_id="owner/test-repo",
            name="different-name",
            owner="owner",
            stars=200,
        )

        assert repo1 == repo2  # Same repository_id

    def test_inequality(self):
        """Test inequality when repository_id differs."""
        repo1 = Repository(
            repository_id="owner/test-repo1",
            name="test-repo",
            owner="owner",
        )
        repo2 = Repository(
            repository_id="owner/test-repo2",
            name="test-repo",
            owner="owner",
        )

        assert repo1 != repo2


class TestRepositoryImmutability:
    """Test immutability of Repository entity."""

    def test_immutable(self):
        """Test that Repository is immutable (frozen dataclass)."""
        repo = Repository(
            repository_id="owner/test-repo",
            name="test-repo",
            owner="owner",
        )

        with pytest.raises(FrozenInstanceError):
            repo.name = "new-name"
