def update_user_record(users, user_id, updates):
    """Update a user record in place and return the updated record (variant 3)."""
    if user_id not in users:
        raise KeyError(f"User {user_id!r} not found")

    record = users[user_id]
    for key, value in updates.items():
        record[key] = value
    return record
