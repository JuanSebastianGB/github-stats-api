"""Tests for PandasProcessor."""

import pytest
from datetime import datetime

from github_stats.infrastructure.processing.pandas_processor import (
    PandasProcessor,
    CommitAnalysis,
    PRAnalysis,
    LanguageDistribution,
)


@pytest.fixture
def processor():
    """Create a PandasProcessor instance."""
    return PandasProcessor()


class TestCommitAnalysis:
    """Test commit analysis functionality."""

    def test_analyze_empty_commits(self, processor):
        """Test analyzing empty commits list."""
        result = processor.analyze_commits([])

        assert result.total_commits == 0
        assert result.unique_authors == 0
        assert result.longest_streak == 0

    def test_analyze_commits_basic(self, processor, mock_github_commits_response):
        """Test basic commit analysis."""
        result = processor.analyze_commits(mock_github_commits_response)

        assert result.total_commits == 2
        assert result.unique_authors >= 1
        assert result.longest_streak >= 1

    def test_analyze_commits_with_date_extraction(self, processor):
        """Test commit analysis with date extraction from nested commit object."""
        commits = [
            {
                "sha": "abc123",
                "commit": {
                    "message": "Test commit 1",
                    "committer": {"date": "2024-01-15T10:30:00Z"},
                    "author": {"name": "Test User"},
                },
                "author": {"login": "testuser"},
            },
            {
                "sha": "def456",
                "commit": {
                    "message": "Test commit 2",
                    "committer": {"date": "2024-01-16T10:30:00Z"},
                    "author": {"name": "Test User"},
                },
                "author": {"login": "testuser"},
            },
        ]

        result = processor.analyze_commits(commits)

        assert result.total_commits == 2
        assert result.commits_by_day is not None
        assert result.commits_by_month is not None


class TestPRAnalysis:
    """Test PR analysis functionality."""

    def test_analyze_empty_prs(self, processor):
        """Test analyzing empty PRs list."""
        result = processor.analyze_pull_requests([])

        assert result.total_prs == 0
        assert result.open_prs == 0
        assert result.closed_prs == 0
        assert result.merged_prs == 0
        assert result.merge_rate == 0.0

    def test_analyze_prs_basic(self, processor, mock_github_prs_response):
        """Test basic PR analysis."""
        result = processor.analyze_pull_requests(mock_github_prs_response)

        assert result.total_prs == 2
        assert result.open_prs >= 1
        assert result.merged_prs >= 1

    def test_analyze_prs_merge_rate(self, processor):
        """Test merge rate calculation."""
        prs = [
            {
                "state": "closed",
                "merged_at": "2024-01-15T14:00:00Z",
                "created_at": "2024-01-10T10:00:00Z",
                "user": {"login": "user1"},
                "comments": 0,
                "additions": 100,
                "deletions": 20,
            },
            {
                "state": "closed",
                "merged_at": "2024-01-15T14:00:00Z",
                "created_at": "2024-01-10T10:00:00Z",
                "user": {"login": "user2"},
                "comments": 0,
                "additions": 50,
                "deletions": 10,
            },
            {
                "state": "open",
                "merged_at": None,
                "created_at": "2024-01-14T10:00:00Z",
                "user": {"login": "user3"},
                "comments": 0,
                "additions": 30,
                "deletions": 10,
            },
        ]

        result = processor.analyze_pull_requests(prs)

        assert result.total_prs == 3
        assert result.merged_prs == 2
        assert result.open_prs == 1
        assert result.merge_rate == pytest.approx(66.67, rel=0.1)


class TestLanguageAnalysis:
    """Test language analysis functionality."""

    def test_analyze_empty_languages(self, processor):
        """Test analyzing empty languages dict."""
        result = processor.analyze_languages({})

        assert result.total_bytes == 0
        assert result.languages == {}
        assert result.percentages == {}
        assert result.primary_language is None

    def test_analyze_languages_basic(self, processor):
        """Test basic language analysis."""
        languages = {
            "Python": 50000,
            "JavaScript": 30000,
            "Shell": 20000,
        }

        result = processor.analyze_languages(languages)

        assert result.total_bytes == 100000
        assert result.primary_language == "Python"
        assert result.percentages["Python"] == 50.0
        assert result.percentages["JavaScript"] == 30.0
        assert result.percentages["Shell"] == 20.0

    def test_analyze_languages_single(self, processor):
        """Test language analysis with single language."""
        languages = {"Python": 100000}

        result = processor.analyze_languages(languages)

        assert result.total_bytes == 100000
        assert result.primary_language == "Python"
        assert result.percentages["Python"] == 100.0


class TestDataFrameConversion:
    """Test DataFrame conversion methods."""

    def test_commits_to_dataframe_empty(self, processor):
        """Test converting empty commits to DataFrame."""
        df = processor.commits_to_dataframe([])

        assert df.empty

    def test_commits_to_dataframe(self, processor, mock_github_commits_response):
        """Test converting commits to DataFrame."""
        df = processor.commits_to_dataframe(mock_github_commits_response)

        assert not df.empty
        assert "sha" in df.columns
        assert "message" in df.columns

    def test_prs_to_dataframe_empty(self, processor):
        """Test converting empty PRs to DataFrame."""
        df = processor.prs_to_dataframe([])

        assert df.empty

    def test_prs_to_dataframe(self, processor, mock_github_prs_response):
        """Test converting PRs to DataFrame."""
        df = processor.prs_to_dataframe(mock_github_prs_response)

        assert not df.empty
        assert "number" in df.columns or "id" in df.columns


class TestContributionProcessing:
    """Test contribution processing."""

    def test_process_empty_contributions(self, processor):
        """Test processing empty contributions."""
        result = processor.process_contributions([])

        assert result["total"] == 0
        assert result["by_repo"] == {}
        assert result["dates"] == []

    def test_process_contributions(self, processor):
        """Test processing contributions."""
        from github_stats.domain.entities.contribution import Contribution
        from github_stats.domain.value_objects.commit_metrics import CommitCount
        from datetime import date as dt

        contributions = [
            Contribution(
                developer_id="user123",
                repository_id="owner/repo1",
                date=dt(2024, 1, 15),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo1",
                date=dt(2024, 1, 16),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
            Contribution(
                developer_id="user123",
                repository_id="owner/repo2",
                date=dt(2024, 1, 17),
                commit_count=CommitCount(
                    total=1, this_week=1, this_month=1, this_year=1
                ),
            ),
        ]

        result = processor.process_contributions(contributions)

        assert result["total"] == 3
        assert result["by_repo"]["owner/repo1"] == 2
        assert result["by_repo"]["owner/repo2"] == 1
        assert len(result["dates"]) == 3


class TestStreakCalculation:
    """Test streak calculation in commit analysis."""

    def test_calculate_streak_single_day(self, processor):
        """Test streak calculation with single day."""
        commits = [
            {
                "sha": "abc123",
                "commit": {
                    "message": "Test",
                    "committer": {"date": "2024-01-15T10:30:00Z"},
                    "author": {"name": "Test User"},
                },
                "author": {"login": "testuser"},
            }
        ]

        result = processor.analyze_commits(commits)

        assert result.longest_streak == 1

    def test_calculate_streak_consecutive(self, processor):
        """Test streak calculation with consecutive days."""
        commits = [
            {
                "sha": f"sha{i}",
                "commit": {
                    "message": f"Test {i}",
                    "committer": {"date": f"2024-01-{10 + i:02d}T10:30:00Z"},
                    "author": {"name": "Test User"},
                },
                "author": {"login": "testuser"},
            }
            for i in range(5)
        ]

        result = processor.analyze_commits(commits)

        assert result.longest_streak == 5
