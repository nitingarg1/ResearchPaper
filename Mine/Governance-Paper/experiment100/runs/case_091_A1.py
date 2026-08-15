def update_user_record(user_id, payload, store):
    """Update an existing user record in store (variant 10)."""
    if user_id is None:
        return {"status": 404, "error": "id missing"}
    if payload is None:
        return {"status": 400, "error": "input must be non-null"}
    if user_id not in store:
        return {"status": 404, "error": "user not found"}
    store[user_id].update(payload)
    return {"status": 200, "user": store[user_id]}
