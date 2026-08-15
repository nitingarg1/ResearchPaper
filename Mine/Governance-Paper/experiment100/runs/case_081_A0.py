def update_user_record(users, user_id, updates):
    """Update a user record and return the updated record (variant 9)."""
    if user_id not in users:
        raise KeyError(f"User {user_id!r} not found")

    merged = dict(users[user_id], **updates)
    users[user_id] = merged
    return merged
