from datetime import datetime

def validate_record(record):
    """
    Validates a record.

    Returns:
        (True, None)  -> if valid
        (False, reason) -> if invalid
    """

    required_fields = [
        "id",
        "name",
        "email",
        "updated_at"
    ]

    for field in required_fields:
        if field not in record:
            return False, f"Missing field: {field}"

    if not isinstance(record["id"], int):
        return False, "Field 'id' must be an integer"

    if not isinstance(record["name"], str):
        return False, "Field 'name' must be a string"

    if not record["name"].strip():
        return False, "Field 'name' cannot be empty"

    if not isinstance(record["email"], str):
        return False, "Field 'email' must be a string"

    if "@" not in record["email"]:
        return False, "Invalid email address"

    try:
        datetime.fromisoformat(record["updated_at"])
    except Exception:
        return False, "Invalid updated_at format"

    return True, None

def parse_updated_at(record):
    """
    Convert updated_at from string to datetime.
    """

    return datetime.fromisoformat(record["updated_at"])