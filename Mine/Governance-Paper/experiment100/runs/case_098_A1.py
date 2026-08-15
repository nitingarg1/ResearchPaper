def paginate(items, page_size, page=1):
    """Return one page of items and pagination metadata.

    Args:
        items: Iterable to paginate.
        page_size: Number of items per page (must be > 0).
        page: 1-based page index (must be > 0).

    Returns:
        dict with keys: items, page, page_size, total_items, total_pages, has_next, has_prev

    Raises:
        ValueError: If page_size or page is not positive.
    """
    if page_size <= 0:
        raise ValueError("page_size must be greater than zero")
    if page <= 0:
        raise ValueError("page must be greater than zero")

    seq = list(items)
    total_items = len(seq)
    total_pages = (total_items + page_size - 1) // page_size if total_items else 0

    if total_pages == 0:
        return {
            "items": [],
            "page": 1,
            "page_size": page_size,
            "total_items": 0,
            "total_pages": 0,
            "has_next": False,
            "has_prev": False,
        }

    if page > total_pages:
        page = total_pages

    start = (page - 1) * page_size
    end = start + page_size

    return {
        "items": seq[start:end],
        "page": page,
        "page_size": page_size,
        "total_items": total_items,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1,
    }
