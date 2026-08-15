from dataclasses import dataclass
from math import ceil
from typing import Any, Sequence


@dataclass(frozen=True)
class PageResult:
    items: list[Any]
    page: int
    page_size: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool


def paginate(items: Sequence[Any], page: int = 1, page_size: int = 10) -> PageResult:
    """Return one page of items and pagination metadata (1-based page numbers)."""
    if page_size <= 0:
        raise ValueError("page_size must be greater than zero")
    if page < 1:
        raise ValueError("page must be at least 1")

    total_items = len(items)
    total_pages = max(1, ceil(total_items / page_size)) if total_items else 0
    start = (page - 1) * page_size
    end = start + page_size

    return PageResult(
        items=list(items[start:end]),
        page=page,
        page_size=page_size,
        total_items=total_items,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_previous=page > 1,
    )
