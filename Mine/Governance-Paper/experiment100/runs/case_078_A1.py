def paginate(items, page=1, page_size=10):
    """Return a page of items from a list.

    Args:
        items: The list to paginate.
        page: 1-based page number.
        page_size: Number of items per page (must be > 0).

    Returns:
        dict with keys: items, page, page_size, total, total_pages, has_next, has_prev.

    Raises:
        ValueError: If page_size <= 0 or page < 1.
    """
    if page_size <= 0:
        raise ValueError("page_size must be greater than zero")
    if page < 1:
        raise ValueError("page must be greater than zero")

    total = len(items)
    total_pages = (total + page_size - 1) // page_size if total else 0
    start = (page - 1) * page_size
    end = start + page_size

    return {
        "items": items[start:end],
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1,
    }
