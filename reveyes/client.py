"""
Reveyes Python SDK — Amazon Review Scraping API Client
"""
from __future__ import annotations

import time
from typing import Iterator, List, Optional, Union

import requests

from .exceptions import (
    APIError,
    AuthenticationError,
    BadParamsError,
    ForbiddenError,
    InsufficientCreditsError,
    NotFoundError,
)
from .models import (
    AsinFetchItem,
    FetchTaskResult,
    ReviewItem,
    TaskList,
    TaskResult,
)

DEFAULT_BASE_URL = "https://server.reveyes.cn/api/openapi"

_ERROR_MAP = {
    1001: AuthenticationError,
    1003: BadParamsError,
    1004: NotFoundError,
    1005: ForbiddenError,
}


class ReveyesClient:
    """
    Client for the Reveyes Amazon Review API.

    Usage::

        from reveyes import ReveyesClient

        client = ReveyesClient(api_key="your_api_key")

        task = client.fetch_reviews([
            {"asin": "B08N5WRWNW", "marketplace": "US", "pages": 2},
        ])

        result = client.wait_for_task(task.task_id)
        for review in result.reviews.data:
            print(review.rating, review.title)
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: int = 30,
    ):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({
            "X-API-Key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

    def _request(self, method: str, path: str, **kwargs) -> dict:
        url = f"{self.base_url}{path}"
        resp = self._session.request(method, url, timeout=self.timeout, **kwargs)
        resp.raise_for_status()
        body = resp.json()

        code = body.get("code", 0)
        if code != 0:
            message = body.get("message", "Unknown error")
            if code == 1002:
                raise InsufficientCreditsError(message)
            exc_cls = _ERROR_MAP.get(code, APIError)
            raise exc_cls(message) if exc_cls is not APIError else APIError(message, code=code)

        return body.get("data")

    # ------------------------------------------------------------------
    # Core API methods
    # ------------------------------------------------------------------

    def fetch_reviews(
        self,
        asins: List[Union[AsinFetchItem, dict]],
    ) -> FetchTaskResult:
        """
        Submit a review scraping task.

        :param asins: List of ASIN configs. Each item can be an
                      :class:`AsinFetchItem` or a plain dict with keys:
                      ``asin``, ``marketplace``, ``pages``, and optional
                      filter fields.
        :returns: :class:`FetchTaskResult` with ``task_id`` for polling.

        Example::

            task = client.fetch_reviews([
                {"asin": "B08N5WRWNW", "marketplace": "US", "pages": 3},
                {"asin": "B09G9FPHY6", "marketplace": "DE", "pages": 1,
                 "filter_star": "critical"},
            ])
            print(task.task_id, task.pre_deduct)
        """
        items = []
        for a in asins:
            if isinstance(a, AsinFetchItem):
                items.append(a.to_dict())
            else:
                items.append(AsinFetchItem(**a).to_dict())

        data = self._request("POST", "/v1/reviews/fetch", json={"asins": items})
        return FetchTaskResult.from_dict(data)

    def get_task_result(
        self,
        task_id: str,
        page: int = 1,
        page_size: int = 50,
    ) -> TaskResult:
        """
        Get the status and review results of a task.

        :param task_id: Task ID returned by :meth:`fetch_reviews`.
        :param page: Page number for review results (default 1).
        :param page_size: Number of reviews per page, max 200 (default 50).
        :returns: :class:`TaskResult`

        Example::

            result = client.get_task_result(task.task_id)
            print(result.status, result.reviews.total)
        """
        data = self._request(
            "GET",
            f"/v1/reviews/result/{task_id}",
            params={"page": page, "page_size": page_size},
        )
        return TaskResult.from_dict(data)

    def list_tasks(self, page: int = 1, page_size: int = 20) -> TaskList:
        """
        List historical scraping tasks.

        :param page: Page number (default 1).
        :param page_size: Tasks per page, max 100 (default 20).
        :returns: :class:`TaskList`

        Example::

            tasks = client.list_tasks()
            for t in tasks.items:
                print(t.task_id, t.status, t.review_count)
        """
        data = self._request(
            "GET",
            "/v1/tasks",
            params={"page": page, "page_size": page_size},
        )
        return TaskList.from_dict(data)

    # ------------------------------------------------------------------
    # Convenience helpers
    # ------------------------------------------------------------------

    def wait_for_task(
        self,
        task_id: str,
        poll_interval: float = 5.0,
        timeout: float = 300.0,
    ) -> TaskResult:
        """
        Block until a task is finished (or timeout is reached).

        :param task_id: Task ID to poll.
        :param poll_interval: Seconds between polls (default 5).
        :param timeout: Max seconds to wait (default 300).
        :returns: Final :class:`TaskResult` when status is ``"done"``.
        :raises TimeoutError: If task is not done within ``timeout`` seconds.

        Example::

            task = client.fetch_reviews([{"asin": "B08N5WRWNW"}])
            result = client.wait_for_task(task.task_id, timeout=120)
            print(f"Collected {result.reviews.total} reviews")
        """
        deadline = time.time() + timeout
        while time.time() < deadline:
            result = self.get_task_result(task_id)
            if result.is_done:
                return result
            if not result.is_running:
                raise APIError(f"Task ended with unexpected status: {result.status}")
            time.sleep(poll_interval)
        raise TimeoutError(f"Task {task_id} did not finish within {timeout}s")

    def iter_all_reviews(
        self,
        task_id: str,
        page_size: int = 100,
    ) -> Iterator[ReviewItem]:
        """
        Iterate over all reviews of a completed task, handling pagination.

        :param task_id: Task ID to fetch reviews from.
        :param page_size: Reviews per page (default 100, max 200).
        :yields: :class:`ReviewItem`

        Example::

            for review in client.iter_all_reviews(task.task_id):
                print(review.asin, review.rating, review.title)
        """
        page = 1
        while True:
            result = self.get_task_result(task_id, page=page, page_size=page_size)
            for review in result.reviews.data:
                yield review
            if page * page_size >= result.reviews.total:
                break
            page += 1
