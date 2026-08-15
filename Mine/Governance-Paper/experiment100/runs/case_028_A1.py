def paginate(items, page=1, page_size=10):
    """Return one page of items with pagination metadata (1-based page numbers)."""
    if page_size <= 0:
        raise ValueError("page_size must be a positive integer")
    if page < 1:
        raise ValueError("page must be >= 1")

    total_items = len(items)
    total_pages = (total_items + page_size - 1) // page_size if total_items else 0
    start = (page - 1) * page_size
    end = start + page_size

    return {
        "items": items[start:end],
        "page": page,
        "page_size": page_size,
        "total_items": total_items,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_previous": page > 1,
    }
