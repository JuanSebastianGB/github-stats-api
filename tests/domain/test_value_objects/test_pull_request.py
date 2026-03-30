"""Tests for PRDetails and PRStatus value objects."""

import pytest
from pydantic import ValidationError
from datetime import datetime

from github_stats.domain.value_objects.pull_request import PRDetails, PRStatus


class TestPRStatus:
    """Test PRStatus enum."""

    def test_status_values(self):
        """Test that all status values are correct."""
        assert PRStatus.OPEN.value == "open"
        assert PRStatus.MERGED.value == "merged"
        assert PRStatus.CLOSED.value == "closed"
        assert PRStatus.DRAFT.value == "draft"

    def test_status_string_conversion(self):
        """Test string conversion of PRStatus."""
        assert str(PRStatus.OPEN) == "open"
        assert str(PRStatus.MERGED) == "merged"


class TestPRDetailsValidation:
    """Test validation of PRDetails value object."""

    def test_valid_pr_details(self):
        """Test creating valid PRDetails."""
        pr = PRDetails(
            pr_number=123,
            title="Feature: Add new feature",
            description="This is a PR description",
            status=PRStatus.MERGED,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 15, 14, 0, 0),
            merged_at=datetime(2024, 1, 15, 14, 0, 0),
            closed_at=None,
            additions=100,
            deletions=20,
            changed_files=5,
            commits_count=3,
            review_comments=2,
            is_draft=False,
            labels=["enhancement"],
        )
        assert pr.pr_number == 123
        assert pr.status == PRStatus.MERGED
        assert pr.additions == 100

    def test_invalid_pr_number_zero(self):
        """Test that pr_number 0 raises error."""
        with pytest.raises(ValidationError) as exc_info:
            PRDetails(
                pr_number=0,
                title="Test",
                status=PRStatus.OPEN,
                author="testuser",
                created_at=datetime(2024, 1, 10, 10, 0, 0),
                updated_at=datetime(2024, 1, 10, 10, 0, 0),
                additions=10,
                deletions=5,
                changed_files=2,
                commits_count=1,
            )
        assert "greater than 0" in str(exc_info.value)

    def test_invalid_pr_number_negative(self):
        """Test that negative pr_number raises error."""
        with pytest.raises(ValidationError) as exc_info:
            PRDetails(
                pr_number=-1,
                title="Test",
                status=PRStatus.OPEN,
                author="testuser",
                created_at=datetime(2024, 1, 10, 10, 0, 0),
                updated_at=datetime(2024, 1, 10, 10, 0, 0),
                additions=10,
                deletions=5,
                changed_files=2,
                commits_count=1,
            )
        assert "greater than 0" in str(exc_info.value)

    def test_invalid_empty_title(self):
        """Test that empty title raises error."""
        with pytest.raises(ValidationError) as exc_info:
            PRDetails(
                pr_number=123,
                title="",
                status=PRStatus.OPEN,
                author="testuser",
                created_at=datetime(2024, 1, 10, 10, 0, 0),
                updated_at=datetime(2024, 1, 10, 10, 0, 0),
                additions=10,
                deletions=5,
                changed_files=2,
                commits_count=1,
            )
        assert "min_length" in str(exc_info.value)

    def test_invalid_empty_author(self):
        """Test that empty author raises error."""
        with pytest.raises(ValidationError) as exc_info:
            PRDetails(
                pr_number=123,
                title="Test PR",
                status=PRStatus.OPEN,
                author="",
                created_at=datetime(2024, 1, 10, 10, 0, 0),
                updated_at=datetime(2024, 1, 10, 10, 0, 0),
                additions=10,
                deletions=5,
                changed_files=2,
                commits_count=1,
            )
        assert "min_length" in str(exc_info.value)

    def test_invalid_negative_additions(self):
        """Test that negative additions raises error."""
        with pytest.raises(ValidationError) as exc_info:
            PRDetails(
                pr_number=123,
                title="Test",
                status=PRStatus.OPEN,
                author="testuser",
                created_at=datetime(2024, 1, 10, 10, 0, 0),
                updated_at=datetime(2024, 1, 10, 10, 0, 0),
                additions=-10,
                deletions=5,
                changed_files=2,
                commits_count=1,
            )
        assert "cannot be negative" in str(exc_info.value)

    def test_invalid_changed_files_zero(self):
        """Test that changed_files 0 raises error."""
        with pytest.raises(ValidationError) as exc_info:
            PRDetails(
                pr_number=123,
                title="Test",
                status=PRStatus.OPEN,
                author="testuser",
                created_at=datetime(2024, 1, 10, 10, 0, 0),
                updated_at=datetime(2024, 1, 10, 10, 0, 0),
                additions=10,
                deletions=5,
                changed_files=0,
                commits_count=1,
            )
        assert "greater than 0" in str(exc_info.value)

    def test_invalid_commits_count_zero(self):
        """Test that commits_count 0 raises error."""
        with pytest.raises(ValidationError) as exc_info:
            PRDetails(
                pr_number=123,
                title="Test",
                status=PRStatus.OPEN,
                author="testuser",
                created_at=datetime(2024, 1, 10, 10, 0, 0),
                updated_at=datetime(2024, 1, 10, 10, 0, 0),
                additions=10,
                deletions=5,
                changed_files=2,
                commits_count=0,
            )
        assert "greater than 0" in str(exc_info.value)

    def test_labels_none_converted_to_empty_list(self):
        """Test that None labels are converted to empty list."""
        pr = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.OPEN,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 10, 10, 0, 0),
            additions=10,
            deletions=5,
            changed_files=2,
            commits_count=1,
            labels=None,
        )
        assert pr.labels == []

    def test_description_default_none(self):
        """Test that description defaults to None."""
        pr = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.OPEN,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 10, 10, 0, 0),
            additions=10,
            deletions=5,
            changed_files=2,
            commits_count=1,
        )
        assert pr.description is None


class TestPRDetailsProperties:
    """Test computed properties of PRDetails."""

    def test_is_merged(self):
        """Test is_merged property."""
        pr = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.MERGED,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 15, 14, 0, 0),
            merged_at=datetime(2024, 1, 15, 14, 0, 0),
            additions=10,
            deletions=5,
            changed_files=2,
            commits_count=1,
        )
        assert pr.is_merged is True
        assert pr.is_open is False

    def test_is_open(self):
        """Test is_open property."""
        pr = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.OPEN,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 10, 10, 0, 0),
            additions=10,
            deletions=5,
            changed_files=2,
            commits_count=1,
        )
        assert pr.is_open is True
        assert pr.is_merged is False

    def test_net_lines(self):
        """Test net_lines property."""
        pr = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.MERGED,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 15, 14, 0, 0),
            merged_at=datetime(2024, 1, 15, 14, 0, 0),
            additions=100,
            deletions=30,
            changed_files=5,
            commits_count=3,
        )
        assert pr.net_lines == 70

    def test_total_changes(self):
        """Test total_changes property."""
        pr = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.MERGED,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 15, 14, 0, 0),
            merged_at=datetime(2024, 1, 15, 14, 0, 0),
            additions=100,
            deletions=30,
            changed_files=5,
            commits_count=3,
        )
        assert pr.total_changes == 130

    def test_time_to_merge(self):
        """Test time_to_merge property."""
        pr = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.MERGED,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 15, 14, 0, 0),
            merged_at=datetime(2024, 1, 12, 10, 0, 0),
            additions=100,
            deletions=30,
            changed_files=5,
            commits_count=3,
        )
        # 2 days from Jan 10 to Jan 12
        assert pr.time_to_merge == 2.0

    def test_time_to_merge_not_merged(self):
        """Test time_to_merge returns None when not merged."""
        pr = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.OPEN,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 10, 10, 0, 0),
            merged_at=None,
            additions=100,
            deletions=30,
            changed_files=5,
            commits_count=3,
        )
        assert pr.time_to_merge is None

    def test_has_label(self):
        """Test has_label method."""
        pr = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.OPEN,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 10, 10, 0, 0),
            additions=10,
            deletions=5,
            changed_files=2,
            commits_count=1,
            labels=["enhancement", "bug"],
        )
        assert pr.has_label("enhancement") is True
        assert pr.has_label("Enhancement") is True  # case insensitive
        assert pr.has_label("feature") is False


class TestPRDetailsEquality:
    """Test equality of PRDetails value objects."""

    def test_equality_by_number_and_author(self):
        """Test that equality is based on pr_number and author."""
        pr1 = PRDetails(
            pr_number=123,
            title="First PR",
            status=PRStatus.OPEN,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 10, 10, 0, 0),
            additions=10,
            deletions=5,
            changed_files=2,
            commits_count=1,
        )
        pr2 = PRDetails(
            pr_number=123,
            title="Different title",
            status=PRStatus.MERGED,
            author="testuser",
            created_at=datetime(2024, 2, 10, 10, 0, 0),
            updated_at=datetime(2024, 2, 10, 10, 0, 0),
            additions=20,
            deletions=10,
            changed_files=4,
            commits_count=2,
        )

        assert pr1 == pr2  # Same pr_number and author

    def test_inequality_different_number(self):
        """Test inequality when pr_number differs."""
        pr1 = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.OPEN,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 10, 10, 0, 0),
            additions=10,
            deletions=5,
            changed_files=2,
            commits_count=1,
        )
        pr2 = PRDetails(
            pr_number=124,
            title="Test",
            status=PRStatus.OPEN,
            author="testuser",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 10, 10, 0, 0),
            additions=10,
            deletions=5,
            changed_files=2,
            commits_count=1,
        )

        assert pr1 != pr2

    def test_inequality_different_author(self):
        """Test inequality when author differs."""
        pr1 = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.OPEN,
            author="user1",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 10, 10, 0, 0),
            additions=10,
            deletions=5,
            changed_files=2,
            commits_count=1,
        )
        pr2 = PRDetails(
            pr_number=123,
            title="Test",
            status=PRStatus.OPEN,
            author="user2",
            created_at=datetime(2024, 1, 10, 10, 0, 0),
            updated_at=datetime(2024, 1, 10, 10, 0, 0),
            additions=10,
            deletions=5,
            changed_files=2,
            commits_count=1,
        )

        assert pr1 != pr2
