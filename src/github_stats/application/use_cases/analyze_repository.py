"""AnalyzeRepositoryUseCase - Application layer use case for repository analysis."""

from dataclasses import dataclass
from typing import Optional

from github_stats.application.dto.stats_dto import RepositoryStatsDTO
from github_stats.domain.entities.repository import Repository
from github_stats.domain.value_objects.language_stats import LanguagePercentages
from github_stats.infrastructure.github.client import AsyncGitHubClient


@dataclass
class AnalyzeRepositoryInput:
    """Input for AnalyzeRepositoryUseCase."""

    owner: str
    repo: str
    token: Optional[str] = None


class AnalyzeRepositoryUseCase:
    """Use case for analyzing a GitHub repository.

    This use case fetches and analyzes repository statistics including:
    - Basic repository info
    - Language statistics
    - Pull request metrics
    """

    def __init__(self, github_client: AsyncGitHubClient):
        """Initialize use case with required dependencies.

        Args:
            github_client: AsyncGitHubClient for API calls
        """
        self._github_client = github_client

    async def execute(self, input_data: AnalyzeRepositoryInput) -> RepositoryStatsDTO:
        """Execute the use case to analyze a repository.

        Args:
            input_data: Input containing owner and repository name

        Returns:
            RepositoryStatsDTO with all computed statistics

        Raises:
            NotFoundError: If repository doesn't exist
            RateLimitError: If GitHub API rate limit is exceeded
            AuthenticationError: If token is invalid
        """
        # Fetch repository data
        repo_response = await self._github_client.get_repository(
            input_data.owner,
            input_data.repo,
        )

        if not repo_response:
            from github_stats.infrastructure.github.exceptions import NotFoundError

            raise NotFoundError("Repository", f"{input_data.owner}/{input_data.repo}")

        # Fetch languages
        languages_bytes = await self._github_client.get_languages(
            input_data.owner,
            input_data.repo,
        )

        # Calculate language percentages
        total_bytes = sum(languages_bytes.values()) if languages_bytes else 1
        languages = {
            lang: (bytes / total_bytes) * 100 for lang, bytes in languages_bytes.items()
        }

        # Fetch PRs and count by status
        pr_counts = {"total": 0, "merged": 0, "open": 0, "closed": 0}
        async for pr in self._github_client.get_pull_requests(
            input_data.owner,
            input_data.repo,
            state="all",
        ):
            pr_counts["total"] += 1
            if pr.is_merged():
                pr_counts["merged"] += 1
            elif pr.is_open():
                pr_counts["open"] += 1
            elif pr.is_closed():
                pr_counts["closed"] += 1

        # Build domain entity
        repository = Repository(
            repository_id=repo_response.full_name,
            name=repo_response.name,
            owner=repo_response.owner.login,
            description=repo_response.description,
            is_private=repo_response.private,
            is_fork=repo_response.fork,
            stars=repo_response.get_stars(),
            forks=repo_response.get_forks(),
            open_issues=repo_response.open_issues_count,
            language=repo_response.language,
            languages=LanguagePercentages(languages=languages),
            default_branch=repo_response.default_branch,
            created_at=repo_response.created_at,
            updated_at=repo_response.updated_at,
            pushed_at=repo_response.pushed_at,
            total_prs=pr_counts["total"],
            merged_prs=pr_counts["merged"],
            open_prs=pr_counts["open"],
            closed_prs=pr_counts["closed"],
        )

        # Convert to DTO
        return self._to_dto(repository)

    def _to_dto(self, repository: Repository) -> RepositoryStatsDTO:
        """Convert domain entity to DTO."""
        return RepositoryStatsDTO(
            repository_id=repository.repository_id,
            name=repository.name,
            owner=repository.owner,
            description=repository.description,
            is_private=repository.is_private,
            is_fork=repository.is_fork,
            stars=repository.stars,
            forks=repository.forks,
            open_issues=repository.open_issues,
            language=repository.language,
            languages=repository.languages.languages,
            total_prs=repository.total_prs,
            merged_prs=repository.merged_prs,
            open_prs=repository.open_prs,
            closed_prs=repository.closed_prs,
            merge_rate=repository.merge_rate,
            url=repository.url,
            created_at=repository.created_at,
            updated_at=repository.updated_at,
            pushed_at=repository.pushed_at,
        )
