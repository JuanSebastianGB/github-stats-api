"""FetchUserStatsUseCase - Application layer use case for fetching developer statistics."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from github_stats.application.dto.stats_dto import DeveloperStatsDTO
from github_stats.domain.entities.contribution import Contribution
from github_stats.domain.entities.developer_profile import DeveloperProfile
from github_stats.domain.value_objects.commit_metrics import CommitCount
from github_stats.domain.value_objects.language_stats import LanguagePercentages
from github_stats.infrastructure.github.client import AsyncGitHubClient
from github_stats.infrastructure.processing.pandas_processor import PandasProcessor


@dataclass
class FetchUserStatsInput:
    """Input for FetchUserStatsUseCase."""

    username: str
    token: Optional[str] = None
    since: Optional[datetime] = None
    until: Optional[datetime] = None


class FetchUserStatsUseCase:
    """Use case for fetching and processing developer statistics.

    This use case orchestrates:
    1. GitHub API client to fetch user data
    2. Domain entities to represent the developer
    3. DTOs to serialize the result

    It follows the application layer pattern - orchestrating domain
    and infrastructure to achieve a specific business goal.
    """

    def __init__(
        self,
        github_client: AsyncGitHubClient,
        pandas_processor: Optional[PandasProcessor] = None,
    ):
        """Initialize use case with required dependencies.

        Args:
            github_client: AsyncGitHubClient for API calls
            pandas_processor: Optional PandasProcessor for data aggregation
        """
        self._github_client = github_client
        self._pandas_processor = pandas_processor or PandasProcessor()

    async def execute(self, input_data: FetchUserStatsInput) -> DeveloperStatsDTO:
        """Execute the use case to fetch developer statistics.

        Args:
            input_data: Input containing username and optional parameters

        Returns:
            DeveloperStatsDTO with all computed statistics

        Raises:
            NotFoundError: If user doesn't exist
            RateLimitError: If GitHub API rate limit is exceeded
            AuthenticationError: If token is invalid
        """
        # Fetch user info to validate username
        user_data = await self._github_client.get_user(input_data.username)

        # Fetch contributions from the user's repositories
        # For now, we'll fetch push events which contain contribution info
        contributions = await self._fetch_user_contributions(
            input_data.username,
            input_data.since,
            input_data.until,
        )

        # Process contributions using pandas
        if contributions:
            processed_data = self._pandas_processor.process_contributions(contributions)
        else:
            processed_data = {
                "total": 0,
                "by_repo": {},
                "dates": [],
                "languages": {},
            }

        # Build domain entity
        developer_profile = self._build_developer_profile(
            user_data["login"],
            user_data.get("id", 0),
            contributions,
            processed_data,
        )

        # Convert to DTO
        return self._to_dto(developer_profile, processed_data)

    async def _fetch_user_contributions(
        self,
        username: str,
        since: Optional[datetime],
        until: Optional[datetime],
    ) -> list[Contribution]:
        """Fetch contributions for a user.

        This is a simplified version that fetches push events.
        In production, you'd fetch from the events API or GraphQL.
        """
        contributions: list[Contribution] = []

        # Default to last year if no date range specified
        if not since:
            since = datetime.now() - timedelta(days=365)
        if not until:
            until = datetime.now()

        try:
            # Get user events (PushEvent contains contribution info)
            client = self._github_client._check_client()
            response = await client.get(
                f"/users/{username}/events", params={"per_page": 100}
            )
            events = self._github_client._handle_response(response)

            for event in events:
                if event.get("type") == "PushEvent":
                    created_at = datetime.fromisoformat(
                        event.get("created_at", "").replace("Z", "+00:00")
                    )

                    if since <= created_at <= until:
                        repo_name = event.get("repo", {}).get("name", "")
                        commits = event.get("payload", {}).get("commits", [])

                        for commit in commits:
                            contribution = Contribution(
                                developer_id=username,
                                repository_id=repo_name,
                                date=created_at.date(),
                                commit_count=CommitCount(total=1),
                            )
                            contributions.append(contribution)
        except Exception:
            # If events API fails, return empty contributions
            pass

        return contributions

    def _build_developer_profile(
        self,
        username: str,
        user_id: int,
        contributions: list[Contribution],
        processed_data: dict,
    ) -> DeveloperProfile:
        """Build DeveloperProfile domain entity from processed data."""
        contribution_dates = processed_data.get("dates", [])

        # Calculate streaks
        from github_stats.domain.services.streak_calculator import StreakCalculator

        streak_result = StreakCalculator.calculate_streak(contributions)

        # Get languages
        languages_data = processed_data.get("languages", {})
        total_bytes = sum(languages_data.values()) if languages_data else 1
        languages = (
            {
                lang: (bytes / total_bytes) * 100
                for lang, bytes in languages_data.items()
            }
            if languages_data
            else {}
        )

        # Ensure languages sum to 100
        if languages:
            lang_percentages = LanguagePercentages(languages=languages)
            languages = lang_percentages.languages
        else:
            languages = {}

        return DeveloperProfile(
            developer_id=str(user_id),
            username=username,
            contributions=tuple(contributions),
            primary_language=max(languages, key=languages.get) if languages else None,
            languages=LanguagePercentages(languages=languages),
            total_contributions=processed_data.get("total", 0),
            longest_streak=streak_result.longest_streak,
            current_streak=streak_result.current_streak,
            first_contribution_date=min(contribution_dates)
            if contribution_dates
            else None,
            last_contribution_date=max(contribution_dates)
            if contribution_dates
            else None,
        )

    def _to_dto(
        self,
        profile: DeveloperProfile,
        processed_data: dict,
    ) -> DeveloperStatsDTO:
        """Convert domain entity to DTO."""
        return DeveloperStatsDTO(
            developer_id=profile.developer_id,
            username=profile.username,
            total_contributions=profile.total_contributions,
            current_streak=profile.current_streak,
            longest_streak=profile.longest_streak,
            first_contribution_date=profile.first_contribution_date,
            last_contribution_date=profile.last_contribution_date,
            primary_language=profile.primary_language,
            languages=profile.languages.languages,
            contributions_by_repo=processed_data.get("by_repo", {}),
            contribution_dates=processed_data.get("dates", []),
        )
