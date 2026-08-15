def paginate(items, page, page_size):
  """Return a slice of items for the given 1-based page."""
  if page_size <= 0:
    raise ValueError("page_size must be greater than zero")
  if page < 1:
    raise ValueError("page must be at least 1")

  start = (page - 1) * page_size
  return items[start : start + page_size]
