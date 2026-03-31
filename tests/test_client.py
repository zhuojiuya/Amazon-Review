"""
Unit tests for ReveyesClient using mocked HTTP responses.
"""
import pytest
import responses as resp_mock

from reveyes import ReveyesClient
from reveyes.exceptions import AuthenticationError, InsufficientCreditsError, BadParamsError

BASE = "https://server.reveyes.cn/api/openapi"


@pytest.fixture
def client():
    return ReveyesClient(api_key="test-key-abc123")


def _ok(data):
    return {"code": 0, "message": "ok", "data": data}


def _fail(code, msg):
    return {"code": code, "message": msg, "data": None}


# ------------------------------------------------------------------
# fetch_reviews
# ------------------------------------------------------------------

@resp_mock.activate
def test_fetch_reviews_success(client):
    resp_mock.add(
        resp_mock.POST,
        f"{BASE}/v1/reviews/fetch",
        json=_ok({
            "task_id": "123456789",
            "status": "pending",
            "total_asins": 1,
            "pre_deduct": 2,
            "created_at": "2024-01-01T00:00:00",
        }),
    )
    task = client.fetch_reviews([{"asin": "B08N5WRWNW", "pages": 2}])
    assert task.task_id == "123456789"
    assert task.pre_deduct == 2


@resp_mock.activate
def test_fetch_reviews_invalid_key(client):
    resp_mock.add(
        resp_mock.POST,
        f"{BASE}/v1/reviews/fetch",
        json=_fail(1001, "API Key 无效或已禁用"),
    )
    with pytest.raises(AuthenticationError):
        client.fetch_reviews([{"asin": "B08N5WRWNW"}])


@resp_mock.activate
def test_fetch_reviews_insufficient_credits(client):
    resp_mock.add(
        resp_mock.POST,
        f"{BASE}/v1/reviews/fetch",
        json=_fail(1002, "积分不足，当前余额 0，本次需要 5 积分"),
    )
    with pytest.raises(InsufficientCreditsError):
        client.fetch_reviews([{"asin": "B08N5WRWNW", "pages": 5}])


# ------------------------------------------------------------------
# get_task_result
# ------------------------------------------------------------------

@resp_mock.activate
def test_get_task_result(client):
    resp_mock.add(
        resp_mock.GET,
        f"{BASE}/v1/reviews/result/123456789",
        json=_ok({
            "task_id": "123456789",
            "status": "done",
            "total_asins": 1,
            "finished_asins": 1,
            "pre_deduct": 2,
            "actual_deduct": 2,
            "created_at": "2024-01-01T00:00:00",
            "finished_at": "2024-01-01T00:01:00",
            "items_summary": [],
            "reviews": {"total": 1, "page": 1, "page_size": 50, "data": [
                {
                    "asin": "B08N5WRWNW", "marketplace": "US",
                    "review_id": "R1", "user_name": "Alice", "profile_url": None,
                    "rating": 5, "title": "Great!", "review_date": "2024-01-01",
                    "review_content": "Loved it", "verified_purchase": 1,
                    "helpful_votes": 3, "product_variant": None,
                    "images": None, "videos": None, "page": 1,
                }
            ]},
        }),
    )
    result = client.get_task_result("123456789")
    assert result.is_done
    assert result.reviews.total == 1
    assert result.reviews.data[0].rating == 5


# ------------------------------------------------------------------
# list_tasks
# ------------------------------------------------------------------

@resp_mock.activate
def test_list_tasks(client):
    resp_mock.add(
        resp_mock.GET,
        f"{BASE}/v1/tasks",
        json=_ok({
            "total": 1, "page": 1, "page_size": 20,
            "items": [{"task_id": "111", "status": "done", "total_asins": 2,
                        "pre_deduct": 4, "actual_deduct": 4,
                        "created_at": "2024-01-01T00:00:00", "finished_at": None}],
        }),
    )
    tasks = client.list_tasks()
    assert tasks.total == 1
    assert tasks.items[0].task_id == "111"
