def paginate(items, page=1, page_size=10):
  """Return a slice of items for the given page (1-based) and page_size."""
  if page_size <= 0:
    raise ValueError("page_size must be greater than zero")
  if page < 1:
    raise ValueError("page must be at least 1")

  start = (page - 1) * page_size
  end = start + page_size
  return items[start:end]
