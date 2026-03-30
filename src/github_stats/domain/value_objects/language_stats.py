"""Language statistics value objects - LanguagePercentages."""

from typing import Optional

from pydantic import BaseModel, Field, model_validator


class LanguagePercentages(BaseModel):
    """Value object representing programming language percentages for a repository or developer.

    This is an immutable value object that validates that all percentages
    sum to exactly 100%.
    """

    languages: dict = Field(
        default_factory=dict,
        description="Mapping of language name to percentage (0-100)",
    )

    @model_validator(mode="before")
    @classmethod
    def validate_before(cls, data: dict) -> dict:
        """Validate input before Pydantic type coercion."""
        if not isinstance(data, dict):
            raise ValueError("Input must be a dictionary")
        languages = data.get("languages", {})
        validated = {}
        for language, percentage in languages.items():
            if not isinstance(language, str) or not language:
                raise ValueError("must be a non-empty string")
            if not isinstance(percentage, (int, float)):
                raise ValueError(f"Percentage for {language} must be a number")
            if percentage < 0 or percentage > 100:
                raise ValueError(
                    f"Percentage for {language} must be between 0 and 100, got {percentage}"
                )
            validated[language] = float(percentage)
        return {"languages": validated}

    @model_validator(mode="after")
    def validate_sum_equals_100(self) -> "LanguagePercentages":
        """Validate that all percentages sum to exactly 100%."""
        if not self.languages:
            return self
        total = sum(self.languages.values())
        if abs(total - 100.0) > 0.01:
            raise ValueError(f"Language percentages must sum to 100%, got {total}%")
        return self

    @classmethod
    def empty(cls) -> "LanguagePercentages":
        """Create an empty LanguagePercentages instance."""
        return cls(languages={})

    @classmethod
    def single_language(
        cls, language: str, percentage: float = 100.0
    ) -> "LanguagePercentages":
        """Create LanguagePercentages with a single language at 100%."""
        return cls(languages={language: percentage})

    def get_percentage(self, language: str) -> Optional[float]:
        """Get the percentage for a specific language."""
        return self.languages.get(language)

    def get_top_language(self) -> Optional[str]:
        """Get the language with the highest percentage."""
        if not self.languages:
            return None
        return max(self.languages, key=self.languages.get)

    def get_languages_above_threshold(self, threshold: float = 5.0) -> dict[str, float]:
        """Get languages with percentage above the threshold."""
        return {lang: pct for lang, pct in self.languages.items() if pct >= threshold}

    def __eq__(self, other: object) -> bool:
        """Two LanguagePercentages are equal if their language maps match."""
        if not isinstance(other, LanguagePercentages):
            return False
        return self.languages == other.languages

    def __hash__(self) -> int:
        """Hash based on the languages dictionary."""
        return hash(frozenset(self.languages.items()))
