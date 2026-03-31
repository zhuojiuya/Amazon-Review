from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, List, Optional


@dataclass
class AsinFetchItem:
    """Single ASIN fetch configuration."""
    asin: str
    marketplace: str = "US"
    pages: int = 1
    filter_star: str = "all_stars"
    filter_sort_by: str = "recent"
    filter_reviewer_type: str = "all_reviews"
    filter_media_type: str = "all_contents"
    filter_variant: str = "all_formats"

    def to_dict(self) -> dict:
        return {
            "asin": self.asin,
            "marketplace": self.marketplace,
            "pages": self.pages,
            "filter_star": self.filter_star,
            "filter_sort_by": self.filter_sort_by,
            "filter_reviewer_type": self.filter_reviewer_type,
            "filter_media_type": self.filter_media_type,
            "filter_variant": self.filter_variant,
        }


@dataclass
class FetchTaskResult:
    """Result of submitting a fetch task."""
    task_id: str
    status: str
    total_asins: int
    pre_deduct: int
    created_at: datetime

    @classmethod
    def from_dict(cls, d: dict) -> "FetchTaskResult":
        return cls(
            task_id=d["task_id"],
            status=d["status"],
            total_asins=d["total_asins"],
            pre_deduct=d["pre_deduct"],
            created_at=datetime.fromisoformat(d["created_at"]) if isinstance(d["created_at"], str) else d["created_at"],
        )


@dataclass
class ReviewItem:
    """A single Amazon review."""
    asin: Optional[str]
    marketplace: Optional[str]
    review_id: Optional[str]
    user_name: Optional[str]
    profile_url: Optional[str]
    rating: Optional[int]
    title: Optional[str]
    review_date: Optional[str]
    review_content: Optional[str]
    verified_purchase: int
    helpful_votes: int
    product_variant: Optional[str]
    images: Optional[Any]
    videos: Optional[Any]
    page: int

    @classmethod
    def from_dict(cls, d: dict) -> "ReviewItem":
        return cls(**{k: d.get(k) for k in cls.__dataclass_fields__})


@dataclass
class TaskItemSummary:
    """Summary of a single ASIN within a task."""
    asin: str
    marketplace: str
    status: str
    pages: int
    actual_pages: int
    review_count: int

    @classmethod
    def from_dict(cls, d: dict) -> "TaskItemSummary":
        return cls(**d)


@dataclass
class ReviewsPage:
    """Paginated reviews result."""
    total: int
    page: int
    page_size: int
    data: List[ReviewItem] = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: dict) -> "ReviewsPage":
        return cls(
            total=d["total"],
            page=d["page"],
            page_size=d["page_size"],
            data=[ReviewItem.from_dict(r) for r in d.get("data", [])],
        )


@dataclass
class TaskResult:
    """Full task result including reviews."""
    task_id: str
    status: str
    total_asins: int
    finished_asins: int
    pre_deduct: int
    actual_deduct: int
    created_at: datetime
    finished_at: Optional[datetime]
    items_summary: List[TaskItemSummary]
    reviews: ReviewsPage

    @property
    def is_done(self) -> bool:
        return self.status == "done"

    @property
    def is_running(self) -> bool:
        return self.status in ("pending", "running")

    @classmethod
    def from_dict(cls, d: dict) -> "TaskResult":
        return cls(
            task_id=d["task_id"],
            status=d["status"],
            total_asins=d["total_asins"],
            finished_asins=d["finished_asins"],
            pre_deduct=d["pre_deduct"],
            actual_deduct=d["actual_deduct"],
            created_at=datetime.fromisoformat(d["created_at"]) if isinstance(d["created_at"], str) else d["created_at"],
            finished_at=datetime.fromisoformat(d["finished_at"]) if d.get("finished_at") and isinstance(d["finished_at"], str) else d.get("finished_at"),
            items_summary=[TaskItemSummary.from_dict(i) for i in d.get("items_summary", [])],
            reviews=ReviewsPage.from_dict(d["reviews"]),
        )


@dataclass
class TaskListItem:
    """Summary of a task in the task list."""
    task_id: str
    status: str
    total_asins: int
    pre_deduct: int
    actual_deduct: int
    created_at: datetime
    finished_at: Optional[datetime]

    @classmethod
    def from_dict(cls, d: dict) -> "TaskListItem":
        return cls(
            task_id=d["task_id"],
            status=d["status"],
            total_asins=d["total_asins"],
            pre_deduct=d["pre_deduct"],
            actual_deduct=d["actual_deduct"],
            created_at=datetime.fromisoformat(d["created_at"]) if isinstance(d["created_at"], str) else d["created_at"],
            finished_at=datetime.fromisoformat(d["finished_at"]) if d.get("finished_at") and isinstance(d["finished_at"], str) else d.get("finished_at"),
        )


@dataclass
class TaskList:
    """Paginated task list."""
    total: int
    page: int
    page_size: int
    items: List[TaskListItem] = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: dict) -> "TaskList":
        return cls(
            total=d["total"],
            page=d["page"],
            page_size=d["page_size"],
            items=[TaskListItem.from_dict(i) for i in d.get("items", [])],
        )
