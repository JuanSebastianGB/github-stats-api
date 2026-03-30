"""GitHub API exceptions."""


class GitHubAPIError(Exception):
    """Base exception for GitHub API errors.
    
    Attributes:
        status_code: HTTP status code from the API response
        message: Error message from the API or this class
    """

    def __init__(self, message: str, status_code: int | None = None) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"GitHub API Error ({status_code}): {message}" if status_code else message)


class RateLimitError(GitHubAPIError):
    """Exception raised when GitHub API rate limit is exceeded.
    
    Attributes:
        reset_timestamp: Unix timestamp when the rate limit resets
        limit: The rate limit that was exceeded
    """

    def __init__(
        self, message: str = "Rate limit exceeded", reset_timestamp: int | None = None, limit: int | None = None
    ) -> None:
        self.reset_timestamp = reset_timestamp
        self.limit = limit
        super().__init__(message, status_code=403)


class NotFoundError(GitHubAPIError):
    """Exception raised when a requested resource is not found.
    
    Attributes:
        resource: The type of resource that was not found
        identifier: The identifier that was used to look up the resource
    """

    def __init__(self, resource: str, identifier: str) -> None:
        self.resource = resource
        self.identifier = identifier
        super().__init__(f"{resource} not found: {identifier}", status_code=404)


class AuthenticationError(GitHubAPIError):
    """Exception raised when authentication fails.
    
    This can happen due to:
    - Invalid token
    - Missing token
    - Insufficient permissions
    """

    def __init__(self, message: str = "Authentication failed") -> None:
        super().__init__(message, status_code=401)


class ValidationError(GitHubAPIError):
    """Exception raised when request validation fails."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=422)
