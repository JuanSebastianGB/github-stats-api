"""GenerateVisualizationUseCase - Application layer use case for generating visualizations."""

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional

from github_stats.application.dto.stats_dto import (
    DeveloperStatsDTO,
    VisualizationDataDTO,
)


@dataclass
class GenerateVisualizationInput:
    """Input for GenerateVisualizationUseCase."""

    chart_type: str  # "heatmap", "languages", "streak", "activity"
    stats: DeveloperStatsDTO
    title: Optional[str] = None


class GenerateVisualizationUseCase:
    """Use case for generating visualization data.

    This use case prepares data in the format needed by matplotlib
    for generating various chart types.
    """

    def execute(self, input_data: GenerateVisualizationInput) -> VisualizationDataDTO:
        """Execute the use case to generate visualization data.

        Args:
            input_data: Input containing chart type and stats

        Returns:
            VisualizationDataDTO with data formatted for charting
        """
        chart_type = input_data.chart_type
        stats = input_data.stats

        if chart_type == "heatmap":
            return self._generate_heatmap(stats, input_data.title)
        elif chart_type == "languages":
            return self._generate_languages_pie(stats, input_data.title)
        elif chart_type == "streak":
            return self._generate_streak_graph(stats, input_data.title)
        elif chart_type == "activity":
            return self._generate_activity_chart(stats, input_data.title)
        else:
            raise ValueError(f"Unknown chart type: {chart_type}")

    def _generate_heatmap(
        self,
        stats: DeveloperStatsDTO,
        title: Optional[str],
    ) -> VisualizationDataDTO:
        """Generate contribution heatmap data.

        Creates a 52-week GitHub-style contribution heatmap.
        """
        contribution_dates = set(stats.contribution_dates)

        # Generate data for the last 365 days
        today = date.today()
        start_date = today - timedelta(days=364)

        # Group by week
        weeks: list[list[dict]] = []
        current_week: list[dict] = []

        # Find the day of week for start date (0 = Monday)
        first_weekday = start_date.weekday()

        # Add empty days for the first week if needed
        for _ in range(first_weekday):
            current_week.append({"date": None, "count": 0, "level": 0})

        current_date = start_date
        while current_date <= today:
            count = 1 if current_date in contribution_dates else 0

            # Determine level (0-4) for heatmap coloring
            level = 0
            if count > 0:
                level = 1
            if count >= 5:
                level = 2
            if count >= 10:
                level = 3
            if count >= 20:
                level = 4

            current_week.append(
                {
                    "date": current_date.isoformat(),
                    "count": count,
                    "level": level,
                }
            )

            if len(current_week) == 7:
                weeks.append(current_week)
                current_week = []

            current_date += timedelta(days=1)

        # Add last week if not complete
        if current_week:
            while len(current_week) < 7:
                current_week.append({"date": None, "count": 0, "level": 0})
            weeks.append(current_week)

        return VisualizationDataDTO(
            chart_type="heatmap",
            title=title or f"Contribution Heatmap - {stats.username}",
            data={
                "weeks": weeks,
                "total_contributions": stats.total_contributions,
            },
            metadata={
                "start_date": start_date.isoformat(),
                "end_date": today.isoformat(),
            },
        )

    def _generate_languages_pie(
        self,
        stats: DeveloperStatsDTO,
        title: Optional[str],
    ) -> VisualizationDataDTO:
        """Generate language pie chart data."""
        languages = stats.languages

        # Sort by percentage and take top 10
        sorted_langs = sorted(
            languages.items(),
            key=lambda x: x[1],
            reverse=True,
        )[:10]

        return VisualizationDataDTO(
            chart_type="languages",
            title=title or f"Languages - {stats.username}",
            data={
                "labels": [lang for lang, _ in sorted_langs],
                "values": [pct for _, pct in sorted_langs],
            },
            metadata={
                "total_languages": len(languages),
            },
        )

    def _generate_streak_graph(
        self,
        stats: DeveloperStatsDTO,
        title: Optional[str],
    ) -> VisualizationDataDTO:
        """Generate streak visualization data."""
        contribution_dates = sorted(set(stats.contribution_dates))

        # Generate data for last 30 days
        today = date.today()
        start_date = today - timedelta(days=29)

        daily_counts: dict[str, int] = {}
        current_date = start_date
        while current_date <= today:
            daily_counts[current_date.isoformat()] = 0
            current_date += timedelta(days=1)

        # Count contributions per day
        for contrib_date in contribution_dates:
            if start_date <= contrib_date <= today:
                daily_counts[contrib_date.isoformat()] += 1

        dates = list(daily_counts.keys())
        counts = list(daily_counts.values())

        return VisualizationDataDTO(
            chart_type="streak",
            title=title or f"Streak Analysis - {stats.username}",
            data={
                "dates": dates,
                "counts": counts,
                "current_streak": stats.current_streak,
                "longest_streak": stats.longest_streak,
            },
            metadata={
                "start_date": start_date.isoformat(),
                "end_date": today.isoformat(),
            },
        )

    def _generate_activity_chart(
        self,
        stats: DeveloperStatsDTO,
        title: Optional[str],
    ) -> VisualizationDataDTO:
        """Generate activity chart by repository."""
        by_repo = stats.contributions_by_repo

        # Sort by count and take top 10
        sorted_repos = sorted(
            by_repo.items(),
            key=lambda x: x[1],
            reverse=True,
        )[:10]

        return VisualizationDataDTO(
            chart_type="activity",
            title=title or f"Activity by Repository - {stats.username}",
            data={
                "repositories": [repo for repo, _ in sorted_repos],
                "contributions": [count for _, count in sorted_repos],
            },
            metadata={
                "total_repositories": len(by_repo),
            },
        )
