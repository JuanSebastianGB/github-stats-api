"""Tests for StreakCalculator domain service."""

import pytest
from datetime import date, timedelta

from github_stats.domain.entities.contribution import Contribution
from github_stats.domain.value_objects.commit_metrics import CommitCount
from github_stats.domain.services.streak_calculator import (
    StreakCalculator,
    StreakResult,
)


class TestStreakCalculatorEmpty:
    """Test streak calculation with empty or minimal contributions."""

    def test_empty_contributions(self):
        """Test streak calculation with empty list."""
        result = StreakCalculator.calculate_streak([])

        assert result.current_streak == 0
        assert result.longest_streak == 0
        assert result.streak_start_date is None
        assert result.streak_end_date is None


class TestStreakCalculatorBasic:
    """Test basic streak calculation."""

    def test_single_contribution(self):
        """Test streak with single contribution."""
        contributions = [
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 15),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
        ]

        result = StreakCalculator.calculate_streak(contributions)

        assert result.current_streak == 1
        assert result.longest_streak == 1
        assert result.streak_start_date == date(2024, 1, 15)
        assert result.streak_end_date == date(2024, 1, 15)

    def test_consecutive_days(self):
        """Test streak with consecutive days."""
        contributions = [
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
                date=date(2024, 1, 16),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 17),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
        ]

        result = StreakCalculator.calculate_streak(contributions)

        assert result.longest_streak == 3
        assert result.longest_streak_start == date(2024, 1, 15)
        assert result.longest_streak_end == date(2024, 1, 17)

    def test_non_consecutive_days(self):
        """Test streak with non-consecutive days."""
        contributions = [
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
        ]

        result = StreakCalculator.calculate_streak(contributions)

        assert result.longest_streak == 1
        assert result.current_streak == 0  # Not active


class TestStreakCalculatorActiveStreak:
    """Test current streak (active) calculation."""

    def test_active_streak_today(self):
        """Test active streak when last contribution was today."""
        today = date.today()

        contributions = [
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=today,
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=today - timedelta(days=1),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=today - timedelta(days=2),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
        ]

        result = StreakCalculator.calculate_streak(contributions)

        assert result.current_streak == 3
        assert result.has_active_streak is True

    def test_active_streak_yesterday(self):
        """Test active streak when last contribution was yesterday."""
        yesterday = date.today() - timedelta(days=1)

        contributions = [
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=yesterday,
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=yesterday - timedelta(days=1),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
        ]

        result = StreakCalculator.calculate_streak(contributions)

        assert result.current_streak == 2
        assert result.has_active_streak is True

    def test_inactive_streak(self):
        """Test inactive streak when last contribution was more than 1 day ago."""
        two_days_ago = date.today() - timedelta(days=2)

        contributions = [
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=two_days_ago,
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=two_days_ago - timedelta(days=1),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
        ]

        result = StreakCalculator.calculate_streak(contributions)

        assert result.current_streak == 0
        assert result.has_active_streak is False


class TestStreakCalculatorMultipleStreaks:
    """Test handling of multiple streaks."""

    def test_longest_streak_not_current(self):
        """Test that longest streak can be different from current streak."""
        # Historical data: longest streak was 5 days, but current is broken
        contributions = [
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 1),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 2),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 3),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 4),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 5),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            # Gap
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 10),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
        ]

        result = StreakCalculator.calculate_streak(contributions)

        assert result.longest_streak == 5
        assert result.current_streak == 0  # Not active


class TestStreakCalculatorDateRange:
    """Test streak calculation within date range."""

    def test_date_range_filter(self):
        """Test calculating streak within a date range."""
        contributions = [
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 1),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 2),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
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
                date=date(2024, 1, 11),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
        ]

        result = StreakCalculator.calculate_streak_for_date_range(
            contributions,
            date(2024, 1, 1),
            date(2024, 1, 5),
        )

        assert result.longest_streak == 2
        assert result.current_streak == 0  # Outside current date


class TestStreakCalculatorHelpers:
    """Test helper methods."""

    def test_is_contribution_on_date(self):
        """Test checking if there's a contribution on a specific date."""
        contributions = [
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
                date=date(2024, 1, 17),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
        ]

        assert (
            StreakCalculator.is_contribution_on_date(contributions, date(2024, 1, 15))
            is True
        )
        assert (
            StreakCalculator.is_contribution_on_date(contributions, date(2024, 1, 16))
            is False
        )
        assert (
            StreakCalculator.is_contribution_on_date(contributions, date(2024, 1, 17))
            is True
        )

    def test_get_consecutive_days(self):
        """Test getting consecutive days count."""
        contributions = [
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
                date=date(2024, 1, 14),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 13),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo",
                date=date(2024, 1, 10),  # Gap
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
        ]

        # Count from Jan 15 backwards
        result = StreakCalculator.get_consecutive_days(contributions, date(2024, 1, 15))
        assert result == 3  # 15, 14, 13

    def test_get_consecutive_days_empty(self):
        """Test consecutive days with empty contributions."""
        result = StreakCalculator.get_consecutive_days([], date(2024, 1, 15))
        assert result == 0


class TestStreakResult:
    """Test StreakResult value object."""

    def test_has_active_streak_property(self):
        """Test has_active_streak property."""
        result_active = StreakResult(
            current_streak=5,
            longest_streak=10,
            streak_start_date=date(2024, 1, 10),
            streak_end_date=date(2024, 1, 14),
            longest_streak_start=date(2024, 1, 1),
            longest_streak_end=date(2024, 1, 10),
        )

        result_inactive = StreakResult(
            current_streak=0,
            longest_streak=10,
            streak_start_date=None,
            streak_end_date=None,
            longest_streak_start=date(2024, 1, 1),
            longest_streak_end=date(2024, 1, 10),
        )

        assert result_active.has_active_streak is True
        assert result_inactive.has_active_streak is False
