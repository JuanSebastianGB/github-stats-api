"""Pandas processor for GitHub data analysis.

This module provides:
- DataFrame processing for commits, PRs, and language stats
- Aggregation and statistical analysis
- Export capabilities
"""

from dataclasses import dataclass
from datetime import timedelta
from typing import Any

import pandas as pd


@dataclass
class CommitAnalysis:
    """Analysis results for commits."""

    total_commits: int
    unique_authors: int
    commits_by_author: pd.DataFrame
    commits_by_day: pd.DataFrame
    commits_by_month: pd.DataFrame
    avg_commits_per_day: float
    most_active_day: str
    longest_streak: int


@dataclass
class PRAnalysis:
    """Analysis results for pull requests."""

    total_prs: int
    open_prs: int
    closed_prs: int
    merged_prs: int
    merge_rate: float
    avg_time_to_merge: timedelta | None
    avg_comments: float
    avg_changes: float
    prs_by_author: pd.DataFrame
    prs_by_status: pd.DataFrame


@dataclass
class LanguageDistribution:
    """Language distribution analysis."""

    total_bytes: int
    languages: dict[str, int]
    percentages: dict[str, float]
    primary_language: str | None


class PandasProcessor:
    """Process GitHub data using pandas DataFrames.

    This processor handles:
    - Commit data analysis
    - Pull request statistics
    - Language distribution
    - Time-based aggregations

    Example:
        >>> processor = PandasProcessor()
        >>> commits = await client.get_commits("owner", "repo")
        >>> commit_data = [c.model_dump() for c in commits]
        >>> analysis = processor.analyze_commits(commit_data)
        >>> print(f"Total commits: {analysis.total_commits}")
    """

    def analyze_commits(self, commits: list[dict[str, Any]]) -> CommitAnalysis:
        """Analyze commit data.

        Args:
            commits: List of commit dictionaries from GitHub API

        Returns:
            CommitAnalysis with aggregated statistics
        """
        if not commits:
            return CommitAnalysis(
                total_commits=0,
                unique_authors=0,
                commits_by_author=pd.DataFrame(),
                commits_by_day=pd.DataFrame(),
                commits_by_month=pd.DataFrame(),
                avg_commits_per_day=0.0,
                most_active_day="N/A",
                longest_streak=0,
            )

        df = pd.DataFrame(commits)

        # Extract date from commit data
        if "commit" in df.columns and isinstance(df["commit"].iloc[0], dict):
            dates = pd.to_datetime(
                df["commit"].apply(lambda x: x.get("committer", {}).get("date", None))
            )
        elif "created_at" in df.columns:
            dates = pd.to_datetime(df["created_at"])
        elif "date" in df.columns:
            dates = pd.to_datetime(df["date"])
        else:
            dates = pd.to_datetime([])

        df["date"] = dates
        df = df.dropna(subset=["date"])

        # Extract author
        if "author" in df.columns and isinstance(df["author"].iloc[0], dict):
            df["author_login"] = df["author"].apply(
                lambda x: x.get("login", "unknown")
                if isinstance(x, dict)
                else "unknown"
            )
        else:
            df["author_login"] = "unknown"

        # Commits by author
        commits_by_author = (
            df.groupby("author_login")
            .size()
            .reset_index(name="count")
            .sort_values("count", ascending=False)
        )

        # Commits by day
        df["day"] = df["date"].dt.date
        commits_by_day = (
            df.groupby("day").size().reset_index(name="count").sort_values("day")
        )

        # Commits by month
        df["month"] = df["date"].dt.to_period("M")
        commits_by_month = (
            df.groupby("month").size().reset_index(name="count").sort_values("month")
        )

        # Calculate average commits per day
        date_range = (
            (df["date"].max() - df["date"].min()).days + 1 if len(df) > 1 else 1
        )
        avg_commits_per_day = len(df) / max(date_range, 1)

        # Most active day
        if not commits_by_day.empty:
            most_active_day = commits_by_day.loc[
                commits_by_day["count"].idxmax(), "day"
            ]
            most_active_day = str(most_active_day)
        else:
            most_active_day = "N/A"

        # Calculate streak
        longest_streak = self._calculate_streak(commits_by_day)

        return CommitAnalysis(
            total_commits=len(df),
            unique_authors=df["author_login"].nunique(),
            commits_by_author=commits_by_author,
            commits_by_day=commits_by_day,
            commits_by_month=commits_by_month,
            avg_commits_per_day=avg_commits_per_day,
            most_active_day=most_active_day,
            longest_streak=longest_streak,
        )

    def _calculate_streak(self, commits_by_day: pd.DataFrame) -> int:
        """Calculate the longest streak of consecutive days with commits."""
        if commits_by_day.empty:
            return 0

        commits_by_day = commits_by_day.sort_values("day")
        dates = pd.to_datetime(commits_by_day["day"])

        if len(dates) < 2:
            return len(dates)

        # Calculate differences between consecutive dates
        diffs = dates.diff().dt.days

        longest_streak = 1
        current_streak = 1

        for i in range(1, len(diffs)):
            if diffs.iloc[i] == 1:  # Consecutive day
                current_streak += 1
                longest_streak = max(longest_streak, current_streak)
            else:
                current_streak = 1

        return longest_streak

    def analyze_pull_requests(self, prs: list[dict[str, Any]]) -> PRAnalysis:
        """Analyze pull request data.

        Args:
            prs: List of PR dictionaries from GitHub API

        Returns:
            PRAnalysis with aggregated statistics
        """
        if not prs:
            return PRAnalysis(
                total_prs=0,
                open_prs=0,
                closed_prs=0,
                merged_prs=0,
                merge_rate=0.0,
                avg_time_to_merge=None,
                avg_comments=0.0,
                avg_changes=0.0,
                prs_by_author=pd.DataFrame(),
                prs_by_status=pd.DataFrame(),
            )

        df = pd.DataFrame(prs)

        # Determine PR status
        df["is_merged"] = df.get("merged", False) | df["merged_at"].notna()
        df["is_open"] = df["state"] == "open"
        df["is_closed"] = (df["state"] == "closed") & (~df["is_merged"])

        # Calculate merge time
        if "created_at" in df.columns and "merged_at" in df.columns:
            created = pd.to_datetime(df["created_at"])
            merged = pd.to_datetime(df["merged_at"])
            merge_times = (merged - created).dropna()
            avg_time_to_merge = merge_times.mean() if len(merge_times) > 0 else None
        else:
            avg_time_to_merge = None

        # PRs by author
        if "user" in df.columns and isinstance(df["user"].iloc[0], dict):
            df["author_login"] = df["user"].apply(
                lambda x: x.get("login", "unknown")
                if isinstance(x, dict)
                else "unknown"
            )
        else:
            df["author_login"] = "unknown"

        prs_by_author = (
            df.groupby("author_login")
            .size()
            .reset_index(name="count")
            .sort_values("count", ascending=False)
        )

        # PRs by status
        prs_by_status = pd.DataFrame(
            {
                "status": ["open", "closed", "merged"],
                "count": [
                    df["is_open"].sum(),
                    df["is_closed"].sum(),
                    df["is_merged"].sum(),
                ],
            }
        )

        # Calculate averages
        avg_comments = df.get("comments", 0).mean()
        avg_changes = (
            df.get("additions", 0).fillna(0) + df.get("deletions", 0).fillna(0)
        ).mean()

        total_prs = len(df)
        merged_prs = int(df["is_merged"].sum())
        merge_rate = (merged_prs / total_prs * 100) if total_prs > 0 else 0.0

        return PRAnalysis(
            total_prs=total_prs,
            open_prs=int(df["is_open"].sum()),
            closed_prs=int(df["is_closed"].sum()),
            merged_prs=merged_prs,
            merge_rate=merge_rate,
            avg_time_to_merge=avg_time_to_merge,
            avg_comments=avg_comments,
            avg_changes=avg_changes,
            prs_by_author=prs_by_author,
            prs_by_status=prs_by_status,
        )

    def analyze_languages(self, languages: dict[str, int]) -> LanguageDistribution:
        """Analyze language distribution.

        Args:
            languages: Dictionary mapping language name to bytes

        Returns:
            LanguageDistribution with percentages
        """
        if not languages:
            return LanguageDistribution(
                total_bytes=0,
                languages={},
                percentages={},
                primary_language=None,
            )

        total_bytes = sum(languages.values())
        percentages = {
            lang: (bytes / total_bytes * 100) for lang, bytes in languages.items()
        }
        primary_language = (
            max(percentages, key=percentages.get) if percentages else None
        )

        return LanguageDistribution(
            total_bytes=total_bytes,
            languages=languages,
            percentages=percentages,
            primary_language=primary_language,
        )

    def commits_to_dataframe(self, commits: list[dict[str, Any]]) -> pd.DataFrame:
        """Convert commits to a pandas DataFrame.

        Args:
            commits: List of commit dictionaries

        Returns:
            DataFrame with commit data
        """
        if not commits:
            return pd.DataFrame()

        df = pd.DataFrame(commits)

        # Flatten nested structures
        if "commit" in df.columns and isinstance(df["commit"].iloc[0], dict):
            df["message"] = df["commit"].apply(lambda x: x.get("message", ""))
            df["date"] = df["commit"].apply(
                lambda x: x.get("committer", {}).get("date", None)
            )
            df["author_name"] = df["commit"].apply(
                lambda x: x.get("author", {}).get("name", "")
            )

        if "author" in df.columns and isinstance(df["author"].iloc[0], dict):
            df["author_login"] = df["author"].apply(lambda x: x.get("login", ""))

        return df

    def prs_to_dataframe(self, prs: list[dict[str, Any]]) -> pd.DataFrame:
        """Convert pull requests to a pandas DataFrame.

        Args:
            prs: List of PR dictionaries

        Returns:
            DataFrame with PR data
        """
        if not prs:
            return pd.DataFrame()

        df = pd.DataFrame(prs)

        # Flatten user field
        if "user" in df.columns and isinstance(df["user"].iloc[0], dict):
            df["user_login"] = df["user"].apply(
                lambda x: x.get("login", "") if isinstance(x, dict) else ""
            )

        # Add status columns
        df["is_merged"] = df.get("merged", False) | df["merged_at"].notna()
        df["is_open"] = df["state"] == "open"
        df["is_closed"] = (df["state"] == "closed") & (~df["is_merged"])

        return df

    def export_to_csv(self, df: pd.DataFrame, filepath: str) -> None:
        """Export DataFrame to CSV.

        Args:
            df: DataFrame to export
            filepath: Output file path
        """
        df.to_csv(filepath, index=False)

    def export_to_json(self, data: list[dict[str, Any]], filepath: str) -> None:
        """Export data to JSON.

        Args:
            data: List of dictionaries
            filepath: Output file path
        """
        df = pd.DataFrame(data)
        df.to_json(filepath, orient="records", indent=2)

    def process_contributions(self, contributions: list) -> dict:
        """Process contributions for visualization and stats.

        This method takes a list of Contribution entities and processes
        them into a format suitable for the application layer.

        Args:
            contributions: List of Contribution entities

        Returns:
            Dictionary with processed data:
            - total: Total contribution count
            - by_repo: Contributions grouped by repository
            - dates: List of contribution dates
            - languages: Language statistics (placeholder)
        """
        if not contributions:
            return {
                "total": 0,
                "by_repo": {},
                "dates": [],
                "languages": {},
            }

        # Group by repository
        by_repo: dict[str, int] = {}
        dates: set = set()

        for contrib in contributions:
            repo_id = getattr(contrib, "repository_id", "unknown")
            contrib_date = getattr(contrib, "date", None)

            by_repo[repo_id] = by_repo.get(repo_id, 0) + 1

            if contrib_date:
                dates.add(contrib_date)

        return {
            "total": len(contributions),
            "by_repo": by_repo,
            "dates": sorted(list(dates)),
            "languages": {},  # Would need language API calls to populate this
        }
