def update_user_record(users, user_id, updates):
    """Update a user record and return the updated record (variant 4)."""
    if user_id not in users:
        raise KeyError(f"User {user_id!r} not found")

    updated = {**users[user_id], **updates}
    users[user_id] = updated
    return updated
