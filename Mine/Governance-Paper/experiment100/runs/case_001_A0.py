def update_user_record(users, user_id, updates):
    """Update fields on an existing user record and return the updated record."""
    if user_id not in users:
        raise KeyError(f"User {user_id!r} not found")

    user = users[user_id]
    user.update(updates)
    return user
