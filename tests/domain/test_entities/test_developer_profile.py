"""Tests for DeveloperProfile entity."""

import pytest
from datetime import date
from dataclasses import FrozenInstanceError

from github_stats.domain.entities.developer_profile import DeveloperProfile
from github_stats.domain.entities.contribution import Contribution
from github_stats.domain.value_objects.commit_metrics import CommitCount
from github_stats.domain.value_objects.language_stats import LanguagePercentages


class TestDeveloperProfileValidation:
    """Test validation of DeveloperProfile entity."""

    def test_valid_developer_profile(self):
        """Test creating a valid DeveloperProfile."""
        profile = DeveloperProfile(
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
            ),
            primary_language="Python",
            languages=LanguagePercentages(
                languages={"Python": 60.0, "TypeScript": 40.0}
            ),
            total_contributions=10,
            longest_streak=5,
            current_streak=3,
            first_contribution_date=date(2023, 6, 1),
            last_contribution_date=date(2024, 1, 15),
        )
        assert profile.developer_id == "user123"
        assert profile.username == "testuser"
        assert profile.total_contributions == 10

    def test_invalid_empty_developer_id(self):
        """Test that empty developer_id raises error."""
        with pytest.raises(ValueError) as exc_info:
            DeveloperProfile(
                developer_id="",
                username="testuser",
            )
        assert "developer_id cannot be empty" in str(exc_info.value)

    def test_invalid_empty_username(self):
        """Test that empty username raises error."""
        with pytest.raises(ValueError) as exc_info:
            DeveloperProfile(
                developer_id="user123",
                username="",
            )
        assert "username cannot be empty" in str(exc_info.value)

    def test_invalid_negative_total_contributions(self):
        """Test that negative total_contributions raises error."""
        with pytest.raises(ValueError) as exc_info:
            DeveloperProfile(
                developer_id="user123",
                username="testuser",
                total_contributions=-1,
            )
        assert "total_contributions cannot be negative" in str(exc_info.value)

    def test_invalid_negative_longest_streak(self):
        """Test that negative longest_streak raises error."""
        with pytest.raises(ValueError) as exc_info:
            DeveloperProfile(
                developer_id="user123",
                username="testuser",
                longest_streak=-1,
            )
        assert "longest_streak cannot be negative" in str(exc_info.value)

    def test_invalid_negative_current_streak(self):
        """Test that negative current_streak raises error."""
        with pytest.raises(ValueError) as exc_info:
            DeveloperProfile(
                developer_id="user123",
                username="testuser",
                current_streak=-1,
            )
        assert "current_streak cannot be negative" in str(exc_info.value)

    def test_invalid_contribution_developer_mismatch(self):
        """Test that contributions from different developers raise error."""
        with pytest.raises(ValueError) as exc_info:
            DeveloperProfile(
                developer_id="user123",
                username="testuser",
                contributions=(
                    Contribution(
                        developer_id="different_user",  # Different developer!
                        repository_id="owner/repo1",
                        date=date(2024, 1, 15),
                        commit_count=CommitCount(
                            total=1, this_week=1, this_month=1, this_year=1
                        ),
                    ),
                ),
            )
        assert "belongs to different developer" in str(exc_info.value)

    def test_default_values(self):
        """Test default values for optional fields."""
        profile = DeveloperProfile(
            developer_id="user123",
            username="testuser",
        )
        assert profile.contributions == ()
        assert profile.primary_language is None
        assert profile.languages == LanguagePercentages.empty()
        assert profile.total_contributions == 0
        assert profile.longest_streak == 0
        assert profile.current_streak == 0
        assert profile.first_contribution_date is None
        assert profile.last_contribution_date is None


class TestDeveloperProfileMethods:
    """Test methods of DeveloperProfile entity."""

    def test_get_contributions_for_repository(self):
        """Test get_contributions_for_repository method."""
        profile = DeveloperProfile(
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
                        total=1, this_week=1, this_month=1, this_year=1
                    ),
                ),
                Contribution(
                    developer_id="user123",
                    repository_id="owner/repo1",
                    date=date(2024, 1, 17),
                    commit_count=CommitCount(
                        total=1, this_week=1, this_month=1, this_year=1
                    ),
                ),
            ),
        )

        repo1_contribs = profile.get_contributions_for_repository("owner/repo1")
        assert len(repo1_contribs) == 2

        repo2_contribs = profile.get_contributions_for_repository("owner/repo2")
        assert len(repo2_contribs) == 1

    def test_get_contributions_in_date_range(self):
        """Test get_contributions_in_date_range method."""
        profile = DeveloperProfile(
            developer_id="user123",
            username="testuser",
            contributions=(
                Contribution(
                    developer_id="user123",
                    repository_id="owner/repo",
                    date=date(2024, 1, 10),
                    commit_count=CommitCount(
                        total=1, this_week=1, this_month=1, this_year=1
                    ),
                ),
                Contribution(
                    developer_id="user123",
                    repository_id="owner/repo",
                    date=date(2024, 1, 15),
                    commit_count=CommitCount(
                        total=1, this_week=1, this_month=1, this_year=1
                    ),
                ),
                Contribution(
                    developer_id="user123",
                    repository_id="owner/repo",
                    date=date(2024, 1, 20),
                    commit_count=CommitCount(
                        total=1, this_week=1, this_month=1, this_year=1
                    ),
                ),
            ),
        )

        range_contribs = profile.get_contributions_in_date_range(
            date(2024, 1, 12),
            date(2024, 1, 17),
        )
        assert len(range_contribs) == 1
        assert range_contribs[0].date == date(2024, 1, 15)

    def test_is_active_true(self):
        """Test is_active property when active."""
        profile = DeveloperProfile(
            developer_id="user123",
            username="testuser",
            current_streak=3,
            last_contribution_date=date(2024, 1, 15),
        )
        assert profile.is_active is True

    def test_is_active_false_no_streak(self):
        """Test is_active property when no streak."""
        profile = DeveloperProfile(
            developer_id="user123",
            username="testuser",
            current_streak=0,
            last_contribution_date=date(2024, 1, 15),
        )
        assert profile.is_active is False

    def test_is_active_false_no_last_date(self):
        """Test is_active property when no last contribution date."""
        profile = DeveloperProfile(
            developer_id="user123",
            username="testuser",
            current_streak=3,
            last_contribution_date=None,
        )
        assert profile.is_active is False


class TestDeveloperProfileEquality:
    """Test equality of DeveloperProfile entities."""

    def test_equality(self):
        """Test equality based on developer_id."""
        profile1 = DeveloperProfile(
            developer_id="user123",
            username="testuser",
            total_contributions=10,
        )
        profile2 = DeveloperProfile(
            developer_id="user123",
            username="different_user",
            total_contributions=20,
        )

        assert profile1 == profile2  # Same developer_id

    def test_inequality(self):
        """Test inequality when developer_id differs."""
        profile1 = DeveloperProfile(
            developer_id="user123",
            username="testuser",
        )
        profile2 = DeveloperProfile(
            developer_id="user456",
            username="testuser",
        )

        assert profile1 != profile2


class TestDeveloperProfileImmutability:
    """Test immutability of DeveloperProfile entity."""

    def test_immutable(self):
        """Test that DeveloperProfile is immutable (frozen dataclass)."""
        profile = DeveloperProfile(
            developer_id="user123",
            username="testuser",
        )

        with pytest.raises(FrozenInstanceError):
            profile.username = "newuser"
