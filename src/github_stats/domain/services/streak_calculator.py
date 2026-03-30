"""Streak calculator domain service - calculates contribution streaks."""

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional

from github_stats.domain.entities.contribution import Contribution


@dataclass(frozen=True)
class StreakResult:
    """Result of streak calculation.

    Immutable value object containing the results of streak calculation.
    """

    current_streak: int
    longest_streak: int
    streak_start_date: Optional[date]
    streak_end_date: Optional[date]
    longest_streak_start: Optional[date]
    longest_streak_end: Optional[date]

    @property
    def has_active_streak(self) -> bool:
        """Check if there is an active streak (current > 0)."""
        return self.current_streak > 0


class StreakCalculator:
    """Domain service for calculating contribution streaks.

    This is a pure domain service with no external dependencies.
    It calculates current and longest streaks from a list of contributions.
    """

    @staticmethod
    def calculate_streak(contributions: list[Contribution]) -> StreakResult:
        """Calculate current and longest streaks from contributions.

        Args:
            contributions: List of contributions to analyze

        Returns:
            StreakResult containing current streak, longest streak, and dates
        """
        if not contributions:
            return StreakResult(
                current_streak=0,
                longest_streak=0,
                streak_start_date=None,
                streak_end_date=None,
                longest_streak_start=None,
                longest_streak_end=None,
            )

        # Get unique contribution dates, sorted
        contribution_dates = sorted(set(c.date for c in contributions))

        if not contribution_dates:
            return StreakResult(
                current_streak=0,
                longest_streak=0,
                streak_start_date=None,
                streak_end_date=None,
                longest_streak_start=None,
                longest_streak_end=None,
            )

        # Calculate streaks
        today = date.today()
        current_streak = 0
        current_streak_start: Optional[date] = None
        current_streak_end: Optional[date] = None

        longest_streak = 0
        longest_streak_start: Optional[date] = None
        longest_streak_end: Optional[date] = None

        temp_streak = 1
        temp_streak_start = contribution_dates[0]
        temp_streak_end = contribution_dates[0]

        for i in range(1, len(contribution_dates)):
            prev_date = contribution_dates[i - 1]
            curr_date = contribution_dates[i]

            # Check if dates are consecutive (or same day)
            if curr_date <= prev_date + timedelta(days=1):
                temp_streak += 1
                temp_streak_end = curr_date
            else:
                # End of a streak
                if temp_streak > longest_streak:
                    longest_streak = temp_streak
                    longest_streak_start = temp_streak_start
                    longest_streak_end = temp_streak_end

                # Start new temp streak
                temp_streak = 1
                temp_streak_start = curr_date
                temp_streak_end = curr_date

        # Check final streak
        if temp_streak > longest_streak:
            longest_streak = temp_streak
            longest_streak_start = temp_streak_start
            longest_streak_end = temp_streak_end

        # Calculate current streak - is the last contribution recent?
        last_contribution_date = contribution_dates[-1]
        days_since_last = (today - last_contribution_date).days

        # Single contribution is always current
        if len(contribution_dates) == 1:
            current_streak = temp_streak
            current_streak_start = temp_streak_start
            current_streak_end = temp_streak_end
        elif days_since_last <= 1:
            # Current streak is active (contribution today or yesterday)
            current_streak = temp_streak
            current_streak_start = temp_streak_start
            current_streak_end = temp_streak_end
        else:
            current_streak = 0
            current_streak_start = None
            current_streak_end = None

        return StreakResult(
            current_streak=current_streak,
            longest_streak=longest_streak,
            streak_start_date=current_streak_start,
            streak_end_date=current_streak_end,
            longest_streak_start=longest_streak_start,
            longest_streak_end=longest_streak_end,
        )

    @staticmethod
    def calculate_streak_for_date_range(
        contributions: list[Contribution], start_date: date, end_date: date
    ) -> StreakResult:
        """Calculate streaks within a specific date range.

        Args:
            contributions: List of contributions to analyze
            start_date: Start of the date range
            end_date: End of the date range

        Returns:
            StreakResult for the date range
        """
        # Filter contributions to the date range
        filtered = [c for c in contributions if start_date <= c.date <= end_date]
        return StreakCalculator.calculate_streak(filtered)

    @staticmethod
    def is_contribution_on_date(
        contributions: list[Contribution], target_date: date
    ) -> bool:
        """Check if there is a contribution on a specific date.

        Args:
            contributions: List of contributions
            target_date: Date to check

        Returns:
            True if there is at least one contribution on the date
        """
        return any(c.date == target_date for c in contributions)

    @staticmethod
    def get_consecutive_days(contributions: list[Contribution], from_date: date) -> int:
        """Get number of consecutive days ending at from_date.

        Args:
            contributions: List of contributions
            from_date: The end date of the streak

        Returns:
            Number of consecutive days
        """
        if not contributions:
            return 0

        contribution_dates = set(c.date for c in contributions)
        consecutive_days = 0
        current_date = from_date

        while current_date in contribution_dates:
            consecutive_days += 1
            current_date -= timedelta(days=1)

        return consecutive_days
