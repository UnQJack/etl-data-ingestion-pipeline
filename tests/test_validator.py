from app.validator import validate_record


def test_valid_record():

    record = {
        "id": 1,
        "name": "Alice",
        "email": "alice@test.com",
        "updated_at": "2026-07-22T10:00:00"
    }

    valid, _ = validate_record(record)

    assert valid


def test_invalid_name():

    record = {
        "id": 1,
        "name": 123,
        "email": "alice@test.com",
        "updated_at": "2026-07-22T10:00:00"
    }

    valid, reason = validate_record(record)

    assert not valid
    assert "name" in reason