def update_user_record(users, user_id, updates):
    """Update an existing user record and return the updated record."""
    if user_id not in users:
        raise KeyError(f"User {user_id!r} not found")

    record = users[user_id]
    for field, value in updates.items():
        record[field] = value
    return record
