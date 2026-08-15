def update_user_record(users, user_id, updates):
    """Update a user record and return the updated record (variant 7)."""
    if user_id not in users:
        raise KeyError(f"User {user_id!r} not found")

    record = users[user_id].copy()
    record.update(updates)
    users[user_id] = record
    return record
