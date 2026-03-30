"""Matplotlib chart generators for GitHub Stats.

This module provides functions to generate various charts using matplotlib:
- Contribution heatmap (GitHub-style)
- Language pie chart
- Streak graph
- Activity bar chart
"""

import base64
from io import BytesIO

import matplotlib
import matplotlib.pyplot as plt
import numpy as np

# Use non-interactive backend for server environments
matplotlib.use("Agg")


class ChartGenerator:
    """Generator class for creating matplotlib charts."""

    # Color scheme matching GitHub's contribution graph
    COLORS = {
        0: "#ebedf0",  # No contributions
        1: "#9be9a8",  # Light green
        2: "#40c463",  # Medium green
        3: "#30a14e",  # Green
        4: "#216e39",  # Dark green
    }

    def generate_heatmap(
        self,
        weeks: list[list[dict]],
        title: str,
        total_contributions: int,
    ) -> bytes:
        """Generate a GitHub-style contribution heatmap.

        Args:
            weeks: List of weeks, each containing 7 days of contribution data
            title: Chart title
            total_contributions: Total number of contributions

        Returns:
            PNG image bytes
        """
        fig, ax = plt.subplots(figsize=(12, 3))

        # Create the heatmap
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

        # Extract levels for each cell
        level_matrix = []
        for week in weeks:
            week_levels = []
            for day in week:
                week_levels.append(day.get("level", 0))
            level_matrix.append(week_levels)

        if level_matrix:
            level_matrix = np.array(level_matrix).T

            # Create heatmap
            cmap = matplotlib.colors.ListedColormap(
                [
                    self.COLORS[0],
                    self.COLORS[1],
                    self.COLORS[2],
                    self.COLORS[3],
                    self.COLORS[4],
                ]
            )

            ax.imshow(level_matrix, cmap=cmap, aspect="auto", vmin=0, vmax=4)

            # Set labels
            ax.set_yticks(range(7))
            ax.set_yticklabels(days)

            # Remove x-axis labels (too many)
            ax.set_xticks([])

            # Title and styling
            ax.set_title(
                f"{title}\n({total_contributions} contributions)", fontsize=12, pad=10
            )
            ax.set_frame_on(False)

            # Remove ticks
            ax.tick_params(axis="both", which="both", length=0)

        plt.tight_layout()

        # Convert to bytes
        img_bytes = self._fig_to_bytes(fig)
        plt.close(fig)

        return img_bytes

    def generate_language_pie(
        self,
        labels: list[str],
        values: list[float],
        title: str,
    ) -> bytes:
        """Generate a language distribution pie chart.

        Args:
            labels: Language names
            values: Percentages
            title: Chart title

        Returns:
            PNG image bytes
        """
        fig, ax = plt.subplots(figsize=(10, 8))

        # Color palette
        colors = plt.cm.Set3(np.linspace(0, 1, len(labels)))

        # Create pie chart
        wedges, texts, autotexts = ax.pie(
            values,
            labels=labels,
            autopct="%1.1f%%",
            colors=colors,
            startangle=90,
            pctdistance=0.75,
        )

        # Style the text
        for text in texts:
            text.set_fontsize(10)
        for autotext in autotexts:
            autotext.set_color("white")
            autotext.set_fontweight("bold")
            autotext.set_fontsize(9)

        ax.set_title(title, fontsize=14, pad=20)

        plt.tight_layout()

        img_bytes = self._fig_to_bytes(fig)
        plt.close(fig)

        return img_bytes

    def generate_streak_graph(
        self,
        dates: list[str],
        counts: list[int],
        current_streak: int,
        longest_streak: int,
        title: str,
    ) -> bytes:
        """Generate a streak visualization line graph.

        Args:
            dates: Date strings (ISO format)
            counts: Contribution counts per day
            current_streak: Current streak count
            longest_streak: Longest streak count
            title: Chart title

        Returns:
            PNG image bytes
        """
        fig, ax = plt.subplots(figsize=(12, 5))

        # Convert dates to matplotlib date format
        from datetime import datetime

        x_dates = [datetime.fromisoformat(d) for d in dates]

        # Create area chart
        ax.fill_between(x_dates, counts, alpha=0.3, color="#30a14e")
        ax.plot(x_dates, counts, color="#216e39", linewidth=2, marker="o", markersize=4)

        # Add streak annotations
        ax.annotate(
            f"Current: {current_streak} days",
            xy=(x_dates[-1], counts[-1] if counts else 0),
            xytext=(10, 20),
            textcoords="offset points",
            fontsize=10,
            color="#216e39",
            fontweight="bold",
        )

        ax.set_title(title, fontsize=14, pad=10)
        ax.set_xlabel("Date", fontsize=11)
        ax.set_ylabel("Contributions", fontsize=11)
        ax.grid(True, alpha=0.3, linestyle="--")

        # Format x-axis dates
        fig.autofmt_xdate()

        plt.tight_layout()

        img_bytes = self._fig_to_bytes(fig)
        plt.close(fig)

        return img_bytes

    def generate_activity_chart(
        self,
        repositories: list[str],
        contributions: list[int],
        title: str,
    ) -> bytes:
        """Generate an activity bar chart by repository.

        Args:
            repositories: Repository names
            contributions: Contribution counts
            title: Chart title

        Returns:
            PNG image bytes
        """
        fig, ax = plt.subplots(figsize=(10, 6))

        # Create horizontal bar chart
        y_pos = np.arange(len(repositories))

        bars = ax.barh(y_pos, contributions, color="#30a14e", height=0.6)

        # Add value labels on bars
        for i, (bar, count) in enumerate(zip(bars, contributions)):
            ax.text(
                bar.get_width() + 0.5,
                bar.get_y() + bar.get_height() / 2,
                f"{count}",
                va="center",
                fontsize=10,
            )

        ax.set_yticks(y_pos)
        ax.set_yticklabels([self._truncate_repo_name(r) for r in repositories])
        ax.invert_yaxis()  # Largest at top

        ax.set_title(title, fontsize=14, pad=10)
        ax.set_xlabel("Contributions", fontsize=11)
        ax.grid(True, axis="x", alpha=0.3, linestyle="--")

        plt.tight_layout()

        img_bytes = self._fig_to_bytes(fig)
        plt.close(fig)

        return img_bytes

    def _fig_to_bytes(self, fig: plt.Figure) -> bytes:
        """Convert matplotlib figure to PNG bytes."""
        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=100, bbox_inches="tight")
        buf.seek(0)
        return buf.getvalue()

    def _truncate_repo_name(self, name: str, max_length: int = 30) -> str:
        """Truncate repository name for display."""
        if len(name) > max_length:
            return name[: max_length - 3] + "..."
        return name


# Singleton instance for reuse
_chart_generator = ChartGenerator()


def get_chart_generator() -> ChartGenerator:
    """Get the chart generator instance."""
    return _chart_generator


def chart_to_base64(image_bytes: bytes) -> str:
    """Convert image bytes to base64 string.

    Args:
        image_bytes: PNG image bytes

    Returns:
        Base64 encoded string
    """
    return base64.b64encode(image_bytes).decode("utf-8")
