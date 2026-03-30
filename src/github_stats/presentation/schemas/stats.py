"""Pydantic schemas for request/response validation in the stats API."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# Request Schemas


class FetchUserStatsRequest(BaseModel):
    """Request schema for fetching user stats."""

    username: str = Field(
        ..., min_length=1, max_length=100, description="GitHub username"
    )
    token: Optional[str] = Field(None, description="GitHub Personal Access Token")
    since: Optional[datetime] = Field(None, description="Start date for contributions")
    until: Optional[datetime] = Field(None, description="End date for contributions")


class AnalyzeRepositoryRequest(BaseModel):
    """Request schema for analyzing a repository."""

    owner: str = Field(
        ..., min_length=1, max_length=100, description="Repository owner"
    )
    repo: str = Field(..., min_length=1, max_length=100, description="Repository name")
    token: Optional[str] = Field(None, description="GitHub Personal Access Token")


class GenerateVisualizationRequest(BaseModel):
    """Request schema for generating visualizations."""

    chart_type: str = Field(
        ..., description="Type of chart: heatmap, languages, streak, activity"
    )
    username: str = Field(
        ..., min_length=1, max_length=100, description="GitHub username"
    )
    token: Optional[str] = Field(None, description="GitHub Personal Access Token")
    title: Optional[str] = Field(None, description="Custom chart title")


# Response Schemas


class DeveloperStatsResponse(BaseModel):
    """Response schema for developer statistics."""

    developer_id: str
    username: str
    total_contributions: int
    current_streak: int
    longest_streak: int
    first_contribution_date: Optional[str] = None
    last_contribution_date: Optional[str] = None
    primary_language: Optional[str] = None
    languages: dict[str, float]
    contributions_by_repo: dict[str, int]
    contribution_dates: list[str]


class RepositoryStatsResponse(BaseModel):
    """Response schema for repository statistics."""

    repository_id: str
    name: str
    owner: str
    description: Optional[str] = None
    is_private: bool
    is_fork: bool
    stars: int
    forks: int
    open_issues: int
    language: Optional[str] = None
    languages: dict[str, float]
    total_prs: int
    merged_prs: int
    open_prs: int
    closed_prs: int
    merge_rate: float
    url: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    pushed_at: Optional[str] = None


class VisualizationDataResponse(BaseModel):
    """Response schema for visualization data."""

    chart_type: str
    title: str
    data: dict
    metadata: dict


class ChartImageResponse(BaseModel):
    """Response schema for chart image (base64 encoded)."""

    chart_type: str
    image_base64: str
    content_type: str = "image/png"


# Health Check


class HealthResponse(BaseModel):
    """Response schema for health check."""

    status: str
    version: str
    timestamp: datetime
