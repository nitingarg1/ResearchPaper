def paginate(items, page=1, page_size=10):
  """Return a page of items with pagination metadata."""
  if page_size <= 0:
    raise ValueError("page_size must be a positive integer")

  if page < 1:
    page = 1

  total_items = len(items)
  total_pages = max(1, (total_items + page_size - 1) // page_size) if total_items else 0

  if total_items == 0:
    return {
      "items": [],
      "page": page,
      "page_size": page_size,
      "total_items": 0,
      "total_pages": 0,
      "has_next": False,
      "has_previous": False,
    }

  if page > total_pages:
    page = total_pages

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
