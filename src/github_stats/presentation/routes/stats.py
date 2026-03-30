"""Stats API routes - main endpoints for GitHub stats."""

from fastapi import APIRouter, HTTPException

from github_stats.application.dto.stats_dto import DeveloperStatsDTO
from github_stats.application.use_cases.analyze_repository import (
    AnalyzeRepositoryInput,
    AnalyzeRepositoryUseCase,
)
from github_stats.application.use_cases.fetch_user_stats import (
    FetchUserStatsInput,
    FetchUserStatsUseCase,
)
from github_stats.application.use_cases.generate_visualization import (
    GenerateVisualizationInput,
    GenerateVisualizationUseCase,
)
from github_stats.infrastructure.github.client import (
    AsyncGitHubClient,
    GitHubClientConfig,
)
from github_stats.presentation.schemas.errors import (
    ErrorResponse,
    RateLimitErrorResponse,
)
from github_stats.presentation.schemas.stats import (
    AnalyzeRepositoryRequest,
    ChartImageResponse,
    DeveloperStatsResponse,
    FetchUserStatsRequest,
    GenerateVisualizationRequest,
    RepositoryStatsResponse,
    VisualizationDataResponse,
)
from github_stats.presentation.visualizations.charts import (
    chart_to_base64,
    get_chart_generator,
)

router = APIRouter(prefix="/api/v1", tags=["stats"])


def _get_github_client(token: str | None = None) -> AsyncGitHubClient:
    """Create a GitHub client with optional token."""
    config = GitHubClientConfig(token=token)
    return AsyncGitHubClient(config)


@router.post(
    "/users/stats",
    response_model=DeveloperStatsResponse,
    responses={
        404: {"model": ErrorResponse, "description": "User not found"},
        429: {"model": RateLimitErrorResponse, "description": "Rate limit exceeded"},
    },
    summary="Fetch user statistics",
    description="Get comprehensive statistics for a GitHub user including contributions, streaks, and languages.",
)
async def fetch_user_stats(request: FetchUserStatsRequest) -> DeveloperStatsResponse:
    """Fetch statistics for a GitHub user.

    This endpoint:
    1. Validates the request
    2. Calls the FetchUserStatsUseCase
    3. Returns the developer statistics
    """
    async with _get_github_client(request.token) as client:
        use_case = FetchUserStatsUseCase(github_client=client)

        try:
            input_data = FetchUserStatsInput(
                username=request.username,
                token=request.token,
                since=request.since,
                until=request.until,
            )

            result: DeveloperStatsDTO = await use_case.execute(input_data)

            return DeveloperStatsResponse(
                developer_id=result.developer_id,
                username=result.username,
                total_contributions=result.total_contributions,
                current_streak=result.current_streak,
                longest_streak=result.longest_streak,
                first_contribution_date=result.first_contribution_date.isoformat()
                if result.first_contribution_date
                else None,
                last_contribution_date=result.last_contribution_date.isoformat()
                if result.last_contribution_date
                else None,
                primary_language=result.primary_language,
                languages=result.languages,
                contributions_by_repo=result.contributions_by_repo,
                contribution_dates=[d.isoformat() for d in result.contribution_dates],
            )

        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/repos/analyze",
    response_model=RepositoryStatsResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Repository not found"},
        429: {"model": RateLimitErrorResponse, "description": "Rate limit exceeded"},
    },
    summary="Analyze repository",
    description="Get comprehensive statistics for a GitHub repository including PR metrics and languages.",
)
async def analyze_repository(
    request: AnalyzeRepositoryRequest,
) -> RepositoryStatsResponse:
    """Analyze a GitHub repository.

    This endpoint:
    1. Validates the request
    2. Calls the AnalyzeRepositoryUseCase
    3. Returns the repository statistics
    """
    async with _get_github_client(request.token) as client:
        use_case = AnalyzeRepositoryUseCase(github_client=client)

        try:
            input_data = AnalyzeRepositoryInput(
                owner=request.owner,
                repo=request.repo,
                token=request.token,
            )

            result = await use_case.execute(input_data)

            return RepositoryStatsResponse(
                repository_id=result.repository_id,
                name=result.name,
                owner=result.owner,
                description=result.description,
                is_private=result.is_private,
                is_fork=result.is_fork,
                stars=result.stars,
                forks=result.forks,
                open_issues=result.open_issues,
                language=result.language,
                languages=result.languages,
                total_prs=result.total_prs,
                merged_prs=result.merged_prs,
                open_prs=result.open_prs,
                closed_prs=result.closed_prs,
                merge_rate=result.merge_rate,
                url=result.url,
                created_at=result.created_at.isoformat() if result.created_at else None,
                updated_at=result.updated_at.isoformat() if result.updated_at else None,
                pushed_at=result.pushed_at.isoformat() if result.pushed_at else None,
            )

        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/visualizations/data",
    response_model=VisualizationDataResponse,
    responses={500: {"model": ErrorResponse}},
    summary="Generate visualization data",
    description="Generate data for a specific chart type without rendering the image.",
)
async def generate_visualization_data(
    request: GenerateVisualizationRequest,
) -> VisualizationDataResponse:
    """Generate visualization data for a chart.

    This endpoint:
    1. Fetches user stats
    2. Generates chart data using the use case
    3. Returns the data (not the image)
    """
    # First, fetch user stats
    async with _get_github_client(request.token) as client:
        fetch_use_case = FetchUserStatsUseCase(github_client=client)

        try:
            input_data = FetchUserStatsInput(
                username=request.username,
                token=request.token,
            )

            stats: DeveloperStatsDTO = await fetch_use_case.execute(input_data)

        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # Now generate visualization data
    viz_use_case = GenerateVisualizationUseCase()

    try:
        viz_input = GenerateVisualizationInput(
            chart_type=request.chart_type,
            stats=stats,
            title=request.title,
        )

        result = viz_use_case.execute(viz_input)

        return VisualizationDataResponse(
            chart_type=result.chart_type,
            title=result.title,
            data=result.data,
            metadata=result.metadata,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/visualizations/image",
    response_model=ChartImageResponse,
    responses={500: {"model": ErrorResponse}},
    summary="Generate visualization image",
    description="Generate a chart image (PNG) for a specific chart type.",
)
async def generate_visualization_image(
    request: GenerateVisualizationRequest,
) -> ChartImageResponse:
    """Generate a chart image for a user.

    This endpoint:
    1. Fetches user stats
    2. Generates chart data
    3. Renders the chart using matplotlib
    4. Returns the image as base64
    """
    # First, fetch user stats
    async with _get_github_client(request.token) as client:
        fetch_use_case = FetchUserStatsUseCase(github_client=client)

        try:
            input_data = FetchUserStatsInput(
                username=request.username,
                token=request.token,
            )

            stats: DeveloperStatsDTO = await fetch_use_case.execute(input_data)

        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # Generate visualization data
    viz_use_case = GenerateVisualizationUseCase()

    try:
        viz_input = GenerateVisualizationInput(
            chart_type=request.chart_type,
            stats=stats,
            title=request.title,
        )

        viz_data = viz_use_case.execute(viz_input)

        # Generate the chart image
        chart_gen = get_chart_generator()

        if request.chart_type == "heatmap":
            image_bytes = chart_gen.generate_heatmap(
                weeks=viz_data.data["weeks"],
                title=viz_data.title,
                total_contributions=viz_data.data["total_contributions"],
            )
        elif request.chart_type == "languages":
            image_bytes = chart_gen.generate_language_pie(
                labels=viz_data.data["labels"],
                values=viz_data.data["values"],
                title=viz_data.title,
            )
        elif request.chart_type == "streak":
            image_bytes = chart_gen.generate_streak_graph(
                dates=viz_data.data["dates"],
                counts=viz_data.data["counts"],
                current_streak=viz_data.data["current_streak"],
                longest_streak=viz_data.data["longest_streak"],
                title=viz_data.title,
            )
        elif request.chart_type == "activity":
            image_bytes = chart_gen.generate_activity_chart(
                repositories=viz_data.data["repositories"],
                contributions=viz_data.data["contributions"],
                title=viz_data.title,
            )
        else:
            raise HTTPException(
                status_code=400, detail=f"Unknown chart type: {request.chart_type}"
            )

        return ChartImageResponse(
            chart_type=request.chart_type,
            image_base64=chart_to_base64(image_bytes),
            content_type="image/png",
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
