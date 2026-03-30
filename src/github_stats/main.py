"""FastAPI application entry point for GitHub Stats Dashboard.

This module creates and configures the FastAPI application with:
- API routes
- Error handlers
- CORS middleware
- OpenAPI documentation
"""

import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from github_stats.infrastructure.github.exceptions import (
    AuthenticationError,
    GitHubAPIError,
    NotFoundError,
    RateLimitError,
)
from github_stats.presentation.routes import health, stats
from github_stats.presentation.schemas.errors import ErrorResponse


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan handler.

    This runs on startup and shutdown.
    Use it to initialize resources.
    """
    # Startup
    print("Starting GitHub Stats API...")
    yield
    # Shutdown
    print("Shutting down GitHub Stats API...")


# Create FastAPI application
app = FastAPI(
    title="GitHub Stats Dashboard API",
    description="""
    API for fetching and analyzing GitHub user and repository statistics.
    
    ## Features
    
    - **User Stats**: Fetch comprehensive statistics for GitHub users
    - **Repository Analysis**: Analyze GitHub repositories
    - **Visualizations**: Generate charts and visualizations
    
    ## Authentication
    
    Most endpoints accept an optional `token` parameter for GitHub API 
    authentication. Without a token, you are limited by GitHub's 
    unauthenticated rate limits (60 requests/hour).
    
    To increase rate limits, provide a GitHub Personal Access Token.
    """,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
    """Handle NotFoundError exceptions."""
    return JSONResponse(
        status_code=404,
        content=ErrorResponse(
            error="not_found",
            message=str(exc),
        ).model_dump(),
    )


@app.exception_handler(AuthenticationError)
async def auth_error_handler(
    request: Request, exc: AuthenticationError
) -> JSONResponse:
    """Handle AuthenticationError exceptions."""
    return JSONResponse(
        status_code=401,
        content=ErrorResponse(
            error="authentication_error",
            message=str(exc),
        ).model_dump(),
    )


@app.exception_handler(RateLimitError)
async def rate_limit_handler(request: Request, exc: RateLimitError) -> JSONResponse:
    """Handle RateLimitError exceptions."""
    content = ErrorResponse(
        error="rate_limit_exceeded",
        message=str(exc),
    ).model_dump()

    # Add rate limit specific info
    content["reset_timestamp"] = exc.reset_timestamp
    content["limit"] = exc.limit

    return JSONResponse(
        status_code=429,
        content=content,
    )


@app.exception_handler(GitHubAPIError)
async def github_api_error_handler(
    request: Request, exc: GitHubAPIError
) -> JSONResponse:
    """Handle GitHubAPIError exceptions."""
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="github_api_error",
            message=str(exc),
        ).model_dump(),
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle all other exceptions."""
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="internal_server_error",
            message="An unexpected error occurred",
        ).model_dump(),
    )


# Include routers
app.include_router(health.router)
app.include_router(stats.router)


@app.get("/")
async def root() -> dict:
    """Root endpoint with API information."""
    return {
        "name": "GitHub Stats Dashboard API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn

    # Get port from environment or default to 8000
    port = int(os.getenv("PORT", "8000"))

    uvicorn.run(
        "github_stats.main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
    )
