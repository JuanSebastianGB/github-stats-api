"""Tests for Contribution entity."""

import pytest
from datetime import date
from dataclasses import FrozenInstanceError

from github_stats.domain.entities.contribution import Contribution
from github_stats.domain.value_objects.commit_metrics import CommitCount


class TestContributionValidation:
    """Test validation of Contribution entity."""

    def test_valid_contribution(self):
        """Test creating a valid Contribution."""
        contribution = Contribution(
            developer_id="user123",
            repository_id="owner/repo",
            date=date(2024, 1, 15),
            commit_count=CommitCount(total=1, this_week=1, this_month=1, this_year=1),
            lines_added=50,
            lines_deleted=10,
        )
        assert contribution.developer_id == "user123"
        assert contribution.repository_id == "owner/repo"
        assert contribution.date == date(2024, 1, 15)

    def test_invalid_empty_developer_id(self):
        """Test that empty developer_id raises error."""
        with pytest.raises(ValueError) as exc_info:
            Contribution(
                developer_id="",
                repository_id="owner/repo",
                date=date(2024, 1, 15),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            )
        assert "developer_id cannot be empty" in str(exc_info.value)

    def test_invalid_empty_repository_id(self):
        """Test that empty repository_id raises error."""
        with pytest.raises(ValueError) as exc_info:
            Contribution(
                developer_id="user123",
                repository_id="",
                date=date(2024, 1, 15),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            )
        assert "repository_id cannot be empty" in str(exc_info.value)

    def test_invalid_negative_lines_added(self):
        """Test that negative lines_added raises error."""
        with pytest.raises(ValueError) as exc_info:
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 15),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
                lines_added=-10,
            )
        assert "lines_added cannot be negative" in str(exc_info.value)

    def test_invalid_negative_lines_deleted(self):
        """Test that negative lines_deleted raises error."""
        with pytest.raises(ValueError) as exc_info:
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 15),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
                lines_deleted=-5,
            )
        assert "lines_deleted cannot be negative" in str(exc_info.value)

    def test_default_values(self):
        """Test default values for optional fields."""
        contribution = Contribution(
            developer_id="user123",
            repository_id="owner/repo",
            date=date(2024, 1, 15),
            commit_count=CommitCount(total=1, this_week=1, this_month=1, this_year=1),
        )
        assert contribution.lines_added == 0
        assert contribution.lines_deleted == 0
        assert contribution.pr_merged is False
        assert contribution.commit_details is None


class TestContributionProperties:
    """Test computed properties of Contribution."""

    def test_net_lines_changed(self):
        """Test net_lines_changed property."""
        contribution = Contribution(
            developer_id="user123",
            repository_id="owner/repo",
            date=date(2024, 1, 15),
            commit_count=CommitCount(total=1, this_week=1, this_month=1, this_year=1),
            lines_added=100,
            lines_deleted=30,
        )
        assert contribution.net_lines_changed == 70


class TestContributionEquality:
    """Test equality of Contribution entities."""

    def test_equality(self):
        """Test equality based on identity fields."""
        contrib1 = Contribution(
            developer_id="user123",
            repository_id="owner/repo",
            date=date(2024, 1, 15),
            commit_count=CommitCount(total=1, this_week=1, this_month=1, this_year=1),
            lines_added=50,
            lines_deleted=10,
        )
        contrib2 = Contribution(
            developer_id="user123",
            repository_id="owner/repo",
            date=date(2024, 1, 15),
            commit_count=CommitCount(total=2, this_week=2, this_month=2, this_year=2),
            lines_added=100,
            lines_deleted=20,
        )

        assert contrib1 == contrib2  # Same identity fields

    def test_inequality_different_date(self):
        """Test inequality when date differs."""
        contrib1 = Contribution(
            developer_id="user123",
            repository_id="owner/repo",
            date=date(2024, 1, 15),
            commit_count=CommitCount(total=1, this_week=1, this_month=1, this_year=1),
        )
        contrib2 = Contribution(
            developer_id="user123",
            repository_id="owner/repo",
            date=date(2024, 1, 16),
            commit_count=CommitCount(total=1, this_week=1, this_month=1, this_year=1),
        )

        assert contrib1 != contrib2

    def test_inequality_different_repository(self):
        """Test inequality when repository differs."""
        contrib1 = Contribution(
            developer_id="user123",
            repository_id="owner/repo1",
            date=date(2024, 1, 15),
            commit_count=CommitCount(total=1, this_week=1, this_month=1, this_year=1),
        )
        contrib2 = Contribution(
            developer_id="user123",
            repository_id="owner/repo2",
            date=date(2024, 1, 15),
            commit_count=CommitCount(total=1, this_week=1, this_month=1, this_year=1),
        )

        assert contrib1 != contrib2


class TestContributionImmutability:
    """Test immutability of Contribution entity."""

    def test_immutable(self):
        """Test that Contribution is immutable (frozen dataclass)."""
        contribution = Contribution(
            developer_id="user123",
            repository_id="owner/repo",
            date=date(2024, 1, 15),
            commit_count=CommitCount(total=1, this_week=1, this_month=1, this_year=1),
        )

        with pytest.raises(FrozenInstanceError):
            contribution.developer_id = "newuser"
