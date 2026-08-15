def update_user_record(users, user_id, updates):
    """Update a user record and return the updated record (variant 5)."""
    if user_id not in users:
        raise KeyError(f"User {user_id!r} not found")

    users[user_id] = {**users[user_id], **updates}
    return users[user_id]
