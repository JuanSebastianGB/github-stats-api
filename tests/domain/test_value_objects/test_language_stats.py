"""Tests for LanguagePercentages value object."""

import pytest
from pydantic import ValidationError

from github_stats.domain.value_objects.language_stats import LanguagePercentages


class TestLanguagePercentagesValidation:
    """Test validation of LanguagePercentages value object."""

    def test_valid_percentages(self):
        """Test creating LanguagePercentages with valid percentages."""
        lang_stats = LanguagePercentages(languages={"Python": 50.0, "JavaScript": 50.0})
        assert lang_stats.languages == {"Python": 50.0, "JavaScript": 50.0}

    def test_valid_single_language(self):
        """Test creating LanguagePercentages with a single language at 100%."""
        lang_stats = LanguagePercentages.single_language("Python")
        assert lang_stats.languages == {"Python": 100.0}

    def test_valid_empty(self):
        """Test creating empty LanguagePercentages."""
        lang_stats = LanguagePercentages.empty()
        assert lang_stats.languages == {}

    def test_invalid_percentage_above_100(self):
        """Test that percentages above 100% raise validation error."""
        with pytest.raises(ValidationError) as exc_info:
            LanguagePercentages(languages={"Python": 101.0})
        assert "between 0 and 100" in str(exc_info.value)

    def test_invalid_percentage_negative(self):
        """Test that negative percentages raise validation error."""
        with pytest.raises(ValidationError) as exc_info:
            LanguagePercentages(languages={"Python": -10.0})
        assert "between 0 and 100" in str(exc_info.value)

    def test_invalid_sum_not_100(self):
        """Test that percentages not summing to 100% raise validation error."""
        with pytest.raises(ValidationError) as exc_info:
            LanguagePercentages(languages={"Python": 50.0, "JavaScript": 40.0})
        assert "must sum to 100%" in str(exc_info.value)

    def test_valid_sum_with_tolerance(self):
        """Test that percentages summing close to 100% are valid (floating point tolerance)."""
        lang_stats = LanguagePercentages(
            languages={"Python": 33.33, "JavaScript": 33.33, "Go": 33.34}
        )
        assert lang_stats.languages == {
            "Python": 33.33,
            "JavaScript": 33.33,
            "Go": 33.34,
        }

    def test_invalid_empty_language_name(self):
        """Test that empty language names raise validation error."""
        with pytest.raises(ValidationError) as exc_info:
            LanguagePercentages(languages={"": 100.0})
        assert "non-empty string" in str(exc_info.value)

    def test_invalid_language_name_type(self):
        """Test that non-string language names raise validation error."""
        with pytest.raises(ValidationError) as exc_info:
            LanguagePercentages(languages={123: 100.0})
        assert "must be a non-empty string" in str(exc_info.value)


class TestLanguagePercentagesMethods:
    """Test methods of LanguagePercentages value object."""

    def test_get_percentage(self):
        """Test getting percentage for a specific language."""
        lang_stats = LanguagePercentages(languages={"Python": 60.0, "JavaScript": 40.0})
        assert lang_stats.get_percentage("Python") == 60.0
        assert lang_stats.get_percentage("Ruby") is None

    def test_get_top_language(self):
        """Test getting the language with highest percentage."""
        lang_stats = LanguagePercentages(
            languages={"Python": 60.0, "JavaScript": 30.0, "Go": 10.0}
        )
        assert lang_stats.get_top_language() == "Python"

    def test_get_top_language_empty(self):
        """Test getting top language from empty languages."""
        lang_stats = LanguagePercentages.empty()
        assert lang_stats.get_top_language() is None

    def test_get_languages_above_threshold(self):
        """Test getting languages above a threshold."""
        lang_stats = LanguagePercentages(
            languages={"Python": 55.0, "JavaScript": 25.0, "Go": 15.0, "Rust": 5.0}
        )
        above_10 = lang_stats.get_languages_above_threshold(10.0)
        assert "Python" in above_10
        assert "JavaScript" in above_10
        assert "Go" in above_10
        assert "Rust" not in above_10

    def test_equality(self):
        """Test equality comparison."""
        lang1 = LanguagePercentages(languages={"Python": 60.0, "JavaScript": 40.0})
        lang2 = LanguagePercentages(languages={"Python": 60.0, "JavaScript": 40.0})
        lang3 = LanguagePercentages(languages={"Python": 50.0, "JavaScript": 50.0})

        assert lang1 == lang2
        assert lang1 != lang3

    def test_hash(self):
        """Test hashing."""
        lang1 = LanguagePercentages(languages={"Python": 60.0, "JavaScript": 40.0})
        lang2 = LanguagePercentages(languages={"Python": 60.0, "JavaScript": 40.0})

        assert hash(lang1) == hash(lang2)
