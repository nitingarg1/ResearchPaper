def paginate(items, page_size, page=1):
    """Return a page of items from a list.

    Args:
        items: The list to paginate.
        page_size: Number of items per page (must be positive).
        page: 1-based page number (default 1).

  Returns:
        dict with keys: items, page, page_size, total_items, total_pages, has_next, has_prev

    Raises:
        ValueError: If page_size <= 0 or page < 1.
    """
    if page_size <= 0:
        raise ValueError("page_size must be a positive integer")
    if page < 1:
        raise ValueError("page must be at least 1")

    total_items = len(items)
    total_pages = max(1, (total_items + page_size - 1) // page_size) if total_items else 1
    page = min(page, total_pages)

    start = (page - 1) * page_size
    end = start + page_size

    return {
        "items": items[start:end],
        "page": page,
        "page_size": page_size,
        "total_items": total_items,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1,
    }
