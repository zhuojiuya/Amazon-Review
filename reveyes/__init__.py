"""
Reveyes SDK — Amazon Review Scraping API

Quick start::

    from reveyes import ReveyesClient

    client = ReveyesClient(api_key="your_api_key")
    task = client.fetch_reviews([{"asin": "B08N5WRWNW", "marketplace": "US", "pages": 2}])
    result = client.wait_for_task(task.task_id)
    for review in result.reviews.data:
        print(review.rating, review.title)
"""

from .client import ReveyesClient
from .models import AsinFetchItem, FetchTaskResult, ReviewItem, TaskList, TaskListItem, TaskResult
from .exceptions import (
    ReveyesError,
    AuthenticationError,
    InsufficientCreditsError,
    BadParamsError,
    NotFoundError,
    ForbiddenError,
    APIError,
)

__version__ = "0.1.1"
__all__ = [
    "ReveyesClient",
    "AsinFetchItem",
    "FetchTaskResult",
    "ReviewItem",
    "TaskList",
    "TaskListItem",
    "TaskResult",
    "ReveyesError",
    "AuthenticationError",
    "InsufficientCreditsError",
    "BadParamsError",
    "NotFoundError",
    "ForbiddenError",
    "APIError",
]
