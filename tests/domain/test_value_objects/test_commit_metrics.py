"""Tests for CommitCount and CommitDetails value objects."""

import pytest
from pydantic import ValidationError
from datetime import datetime

from github_stats.domain.value_objects.commit_metrics import CommitCount, CommitDetails


class TestCommitCountValidation:
    """Test validation of CommitCount value object."""

    def test_valid_commit_count(self):
        """Test creating valid CommitCount."""
        commit_count = CommitCount(
            total=100,
            this_week=10,
            this_month=40,
            this_year=90,
        )
        assert commit_count.total == 100
        assert commit_count.this_week == 10
        assert commit_count.this_month == 40
        assert commit_count.this_year == 90

    def test_valid_zero_counts(self):
        """Test creating CommitCount with all zeros."""
        commit_count = CommitCount(
            total=0,
            this_week=0,
            this_month=0,
            this_year=0,
        )
        assert commit_count.total == 0

    def test_invalid_negative_total(self):
        """Test that negative total raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            CommitCount(total=-1, this_week=0, this_month=0, this_year=0)
        assert "cannot be negative" in str(exc_info.value)

    def test_invalid_negative_this_week(self):
        """Test that negative this_week raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            CommitCount(total=0, this_week=-1, this_month=0, this_year=0)
        assert "cannot be negative" in str(exc_info.value)

    def test_invalid_negative_this_month(self):
        """Test that negative this_month raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            CommitCount(total=0, this_week=0, this_month=-1, this_year=0)
        assert "cannot be negative" in str(exc_info.value)

    def test_invalid_negative_this_year(self):
        """Test that negative this_year raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            CommitCount(total=0, this_week=0, this_month=0, this_year=-1)
        assert "cannot be negative" in str(exc_info.value)


class TestCommitCountEquality:
    """Test equality of CommitCount value objects."""

    def test_equality(self):
        """Test equality comparison."""
        cc1 = CommitCount(total=100, this_week=10, this_month=40, this_year=90)
        cc2 = CommitCount(total=100, this_week=10, this_month=40, this_year=90)
        cc3 = CommitCount(total=100, this_week=5, this_month=40, this_year=90)

        assert cc1 == cc2
        assert cc1 != cc3

    def test_hash(self):
        """Test hashing."""
        cc1 = CommitCount(total=100, this_week=10, this_month=40, this_year=90)
        cc2 = CommitCount(total=100, this_week=10, this_month=40, this_year=90)

        assert hash(cc1) == hash(cc2)


class TestCommitDetailsValidation:
    """Test validation of CommitDetails value object."""

    def test_valid_commit_details(self):
        """Test creating valid CommitDetails."""
        commit = CommitDetails(
            sha="a" * 40,
            message="feat: Add new feature",
            author="testuser",
            authored_at=datetime(2024, 1, 15, 10, 30, 0),
            committed_at=datetime(2024, 1, 15, 12, 0, 0),
            additions=100,
            deletions=20,
        )
        assert commit.sha == "a" * 40
        assert commit.additions == 100
        assert commit.deletions == 20

    def test_valid_lowercase_sha(self):
        """Test creating CommitDetails with lowercase SHA."""
        commit = CommitDetails(
            sha="abc123def456789012345678901234567890abcdef",
            message="test",
            author="testuser",
            authored_at=datetime(2024, 1, 15, 10, 30, 0),
            committed_at=datetime(2024, 1, 15, 12, 0, 0),
            additions=10,
            deletions=5,
        )
        assert commit.sha == "abc123def456789012345678901234567890abcdef"

    def test_invalid_sha_too_short(self):
        """Test that SHA shorter than 40 characters raises error."""
        with pytest.raises(ValidationError) as exc_info:
            CommitDetails(
                sha="abc123",
                message="test",
                author="testuser",
                authored_at=datetime(2024, 1, 15, 10, 30, 0),
                committed_at=datetime(2024, 1, 15, 12, 0, 0),
                additions=10,
                deletions=5,
            )
        assert "min_length" in str(exc_info.value)

    def test_invalid_sha_too_long(self):
        """Test that SHA longer than 42 characters raises error."""
        with pytest.raises(ValidationError) as exc_info:
            CommitDetails(
                sha="a" * 43,
                message="test",
                author="testuser",
                authored_at=datetime(2024, 1, 15, 10, 30, 0),
                committed_at=datetime(2024, 1, 15, 12, 0, 0),
                additions=10,
                deletions=5,
            )
        assert "max_length" in str(exc_info.value)

    def test_invalid_sha_invalid_hex(self):
        """Test that non-hex SHA raises error."""
        with pytest.raises(ValidationError) as exc_info:
            CommitDetails(
                sha="g" * 40,  # Invalid hex character
                message="test",
                author="testuser",
                authored_at=datetime(2024, 1, 15, 10, 30, 0),
                committed_at=datetime(2024, 1, 15, 12, 0, 0),
                additions=10,
                deletions=5,
            )
        assert "valid 40-character hex string" in str(exc_info.value)

    def test_invalid_empty_message(self):
        """Test that empty message raises error."""
        with pytest.raises(ValidationError) as exc_info:
            CommitDetails(
                sha="a" * 40,
                message="",
                author="testuser",
                authored_at=datetime(2024, 1, 15, 10, 30, 0),
                committed_at=datetime(2024, 1, 15, 12, 0, 0),
                additions=10,
                deletions=5,
            )
        assert "min_length" in str(exc_info.value)

    def test_invalid_negative_additions(self):
        """Test that negative additions raises error."""
        with pytest.raises(ValidationError) as exc_info:
            CommitDetails(
                sha="a" * 40,
                message="test",
                author="testuser",
                authored_at=datetime(2024, 1, 15, 10, 30, 0),
                committed_at=datetime(2024, 1, 15, 12, 0, 0),
                additions=-10,
                deletions=5,
            )
        assert "cannot be negative" in str(exc_info.value)

    def test_invalid_negative_deletions(self):
        """Test that negative deletions raises error."""
        with pytest.raises(ValidationError) as exc_info:
            CommitDetails(
                sha="a" * 40,
                message="test",
                author="testuser",
                authored_at=datetime(2024, 1, 15, 10, 30, 0),
                committed_at=datetime(2024, 1, 15, 12, 0, 0),
                additions=10,
                deletions=-5,
            )
        assert "cannot be negative" in str(exc_info.value)


class TestCommitDetailsProperties:
    """Test computed properties of CommitDetails."""

    def test_net_lines(self):
        """Test net_lines property."""
        commit = CommitDetails(
            sha="a" * 40,
            message="test",
            author="testuser",
            authored_at=datetime(2024, 1, 15, 10, 30, 0),
            committed_at=datetime(2024, 1, 15, 12, 0, 0),
            additions=100,
            deletions=30,
        )
        assert commit.net_lines == 70

    def test_impact_score(self):
        """Test impact_score property."""
        commit = CommitDetails(
            sha="a" * 40,
            message="test",
            author="testuser",
            authored_at=datetime(2024, 1, 15, 10, 30, 0),
            committed_at=datetime(2024, 1, 15, 12, 0, 0),
            additions=100,
            deletions=30,
        )
        assert commit.impact_score == 130


class TestCommitDetailsEquality:
    """Test equality of CommitDetails value objects."""

    def test_equality_by_sha(self):
        """Test that equality is based on SHA."""
        sha = "a" * 40
        commit1 = CommitDetails(
            sha=sha,
            message="first message",
            author="user1",
            authored_at=datetime(2024, 1, 15, 10, 30, 0),
            committed_at=datetime(2024, 1, 15, 12, 0, 0),
            additions=10,
            deletions=5,
        )
        commit2 = CommitDetails(
            sha=sha,
            message="different message",
            author="different user",
            authored_at=datetime(2024, 2, 15, 10, 30, 0),
            committed_at=datetime(2024, 2, 15, 12, 0, 0),
            additions=20,
            deletions=10,
        )

        # They should be equal because SHA is the same
        assert commit1 == commit2
