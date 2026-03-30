"""Domain events for GitHub Stats."""

from github_stats.domain.events.milestones import LanguageChangedEvent, MilestoneEvent

__all__ = [
    "LanguageChangedEvent",
    "MilestoneEvent",
]
