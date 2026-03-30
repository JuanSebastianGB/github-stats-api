# GitHub Stats Dashboard - Backend

A FastAPI-based backend service for fetching, analyzing, and visualizing GitHub user and repository statistics.

## The Problem

GitHub provides a powerful API, but extracting meaningful insights from it requires significant effort:

1. **Fragmented Data**: User statistics are scattered across multiple endpoints (user profile, events, repositories, contributions)
2. **Complex Processing**: Calculating metrics like contribution streaks, language percentages, and activity trends requires aggregating and processing raw API responses
3. **Rate Limiting**: Unauthenticated requests are limited to 60 requests/hour, making it difficult to build reliable applications
4. **No Built-in Analytics**: GitHub doesn't provide streak calculations, contribution heatmaps data, or repository analysis out of the box

## The Solution

This project provides a unified REST API that:

- **Consolidates GitHub Data**: Aggregates user profile, events, repositories, and contribution data into a single response
- **Calculates Advanced Metrics**: Computes streaks (current/longest), language percentages, and contribution trends using domain logic
- **Generates Visualizations**: Creates charts (heatmaps, pie charts, streak graphs, activity charts) as base64-encoded images
- **Handles Rate Limiting**: Implements intelligent caching and supports authenticated requests for higher rate limits (5,000 requests/hour)
- **Follows Clean Architecture**: Uses domain-driven design with clear separation between application, domain, and infrastructure layers

## Features

### User Statistics
- Total contributions count
- Current and longest contribution streaks
- First and last contribution dates
- Primary programming language
- Language distribution (percentages)
- Contributions breakdown by repository
- Contribution timeline

### Repository Analysis
- Repository metadata (description, stars, forks, issues)
- Language distribution
- Pull request metrics (total, merged, open, closed)
- Merge rate calculation

### Visualizations
- Contribution heatmap (GitHub-style)
- Language distribution pie chart
- Streak timeline graph
- Activity by repository chart

## Quick Start

### Prerequisites

- Python 3.12 or higher
- GitHub Personal Access Token (optional but recommended)

### Installation

1. Clone the repository and navigate to the backend directory:

```bash
cd backend
```

2. Install dependencies using uv (recommended) or pip:

```bash
# Using uv (faster)
uv sync

# Or using pip
pip install -e .
```

3. Create a `.env` file based on the example:

```bash
cp .env.example .env
```

4. (Optional) Add your GitHub token to `.env`:

```bash
GITHUB_TOKEN=ghp_your_personal_access_token_here
```

### Running the Server

```bash
# Development mode with auto-reload
uvicorn github_stats.main:app --reload

# Or run directly
python -m github_stats.main
```

The API will be available at `http://localhost:8000`

### API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Health Check

```
GET /health
```

Returns the service health status.

### Fetch User Statistics

```
POST /api/v1/users/stats
```

Get comprehensive statistics for a GitHub user.

**Request Body:**
```json
{
  "username": "octocat",
  "token": "optional_github_token",
  "since": "2024-01-01T00:00:00Z",
  "until": "2024-12-31T23:59:59Z"
}
```

**Response:**
```json
{
  "developer_id": "1",
  "username": "octocat",
  "total_contributions": 150,
  "current_streak": 7,
  "longest_streak": 30,
  "first_contribution_date": "2024-01-15",
  "last_contribution_date": "2024-12-20",
  "primary_language": "Python",
  "languages": {
    "Python": 45.5,
    "JavaScript": 30.2,
    "TypeScript": 24.3
  },
  "contributions_by_repo": {
    "octocat/Hello-World": 50,
    "octocat/docs": 100
  },
  "contribution_dates": ["2024-01-15", "2024-01-16", ...]
}
```

### Analyze Repository

```
POST /api/v1/repos/analyze
```

Get comprehensive statistics for a GitHub repository.

**Request Body:**
```json
{
  "owner": "octocat",
  "repo": "Hello-World",
  "token": "optional_github_token"
}
```

### Generate Visualization Data

```
POST /api/v1/visualizations/data
```

Generate chart data without rendering the image.

**Request Body:**
```json
{
  "username": "octocat",
  "chart_type": "heatmap",
  "title": "My Contributions",
  "token": "optional_github_token"
}
```

**Supported Chart Types:**
- `heatmap` - GitHub-style contribution heatmap
- `languages` - Language distribution pie chart
- `streak` - Contribution streak timeline
- `activity` - Activity by repository

### Generate Visualization Image

```
POST /api/v1/visualizations/image
```

Generate a chart image (PNG) as base64.

**Request Body:**
```json
{
  "username": "octocat",
  "chart_type": "heatmap",
  "title": "My Contributions",
  "token": "optional_github_token"
}
```

**Response:**
```json
{
  "chart_type": "heatmap",
  "image_base64": "iVBORw0KGgoAAAANSUhEUgAAA...",
  "content_type": "image/png"
}
```

## Project Structure

```
backend/
├── src/github_stats/
│   ├── application/           # Application layer
│   │   ├── dto/              # Data transfer objects
│   │   └── use_cases/        # Business logic orchestration
│   ├── domain/               # Domain layer (business logic)
│   │   ├── entities/         # Domain entities
│   │   ├── services/         # Domain services
│   │   ├── value_objects/    # Value objects
│   │   └── events/           # Domain events
│   ├── infrastructure/       # Infrastructure layer
│   │   ├── github/           # GitHub API client
│   │   ├── cache/            # Caching implementation
│   │   └── processing/       # Data processing (pandas)
│   └── presentation/         # Presentation layer
│       ├── routes/           # API routes
│       ├── schemas/          # Request/response schemas
│       └── visualizations/   # Chart generation
├── tests/                    # Test suite
├── pyproject.toml           # Project configuration
└── README.md                # This file
```

## Architecture

This project follows **Clean Architecture** principles:

1. **Domain Layer**: Contains business logic (entities, value objects, services) - independent of frameworks
2. **Application Layer**: Orchestrates use cases and defines DTOs
3. **Infrastructure Layer**: Implements external concerns (GitHub API, caching, data processing)
4. **Presentation Layer**: Handles HTTP requests/responses and visualizations

### Key Components

- **AsyncGitHubClient**: Asynchronous client for GitHub REST API with error handling
- **PandasProcessor**: Processes raw contribution data into aggregated metrics
- **StreakCalculator**: Calculates current and longest contribution streaks
- **ChartGenerator**: Creates matplotlib visualizations

## Rate Limits

| Authentication | Requests/Hour |
|--------------|---------------|
| Unauthenticated | 60 |
| Authenticated (PAT) | 5,000 |

Using a GitHub Personal Access Token is recommended for production use.

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GITHUB_TOKEN` | GitHub Personal Access Token | - |
| `CACHE_TTL_SECONDS` | Cache TTL in seconds | 3600 |
| `API_HOST` | Server host | 0.0.0.0 |
| `API_PORT` | Server port | 8000 |

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=github_stats

# Run specific test file
pytest tests/domain/test_services/test_streak_calculator.py
```

## Dependencies

- **FastAPI**: Web framework
- **httpx**: Async HTTP client
- **pandas**: Data processing
- **matplotlib**: Chart generation
- **pydantic**: Data validation
- **uvicorn**: ASGI server

## License

MIT
