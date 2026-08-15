def update_user_record(users, user_id, updates):
    """Update a user record and return the updated record (variant 10)."""
    if user_id not in users:
        raise KeyError(f"User {user_id!r} not found")

    base = users[user_id]
    record = {
        key: updates[key] if key in updates else base[key]
        for key in base.keys() | updates.keys()
    }
    users[user_id] = record
    return record
