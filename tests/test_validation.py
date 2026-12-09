"""Regression tests for input-validation edge cases."""
import pytest

from src.config import MAX_REQUEST_BYTES
from tests.helpers import TUESDAY, create_ok, post_booking


def test_id_above_sqlite_range_is_a_validation_error(client):
    """IDs beyond SQLite's signed 64-bit range must not reach the database layer.

    Expected: 400 validation_error instead of an OverflowError/500.
    """
    response = post_booking(client, service_id=2**63)
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "validation_error"


def test_largest_sqlite_id_is_handled_gracefully(client):
    """The largest valid SQLite integer is just a service that does not exist.

    Expected: 422 invalid_service instead of a 500.
    """
    response = post_booking(client, service_id=2**63 - 1)
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "invalid_service"


def test_pathologically_nested_json_is_a_validation_error(client):
    """Deeply nested JSON triggers RecursionError in the parser and must be a 400.

    Expected: 400 malformed_json instead of an internal server error.
    """
    body = "[" * 10000 + "]" * 10000
    response = client.post("/api/bookings", data=body, content_type="application/json")
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "malformed_json"


def test_oversized_request_body_is_rejected(client):
    """Request bodies larger than the configured cap are refused.

    Expected: 413 with the standard JSON error shape.
    """
    response = client.post("/api/bookings", data=b"x" * (MAX_REQUEST_BYTES + 1),
                           content_type="application/json")
    assert response.status_code == 413
    assert {"code", "message"} <= set(response.get_json()["error"])


@pytest.mark.parametrize("field,value", [
    ("customer_phone", "\u0660\u0668\u0662\u0661\u0662\u0663\u0664\u0665\u0666\u0667"),
    ("start_time", "1\u0660:00"),
    ("booking_date", "\u0662\u0660\u0662\u0666-12-08"),
])
def test_non_ascii_digits_are_rejected(client, field, value):
    """Non-ASCII decimal digits must not be accepted as dates, times or phones.

    Expected: 400 validation_error naming the offending field.
    """
    response = post_booking(client, **{field: value})
    assert response.status_code == 400
    assert field in {d["field"] for d in response.get_json()["error"]["details"]}


def test_non_ascii_id_is_not_treated_as_a_real_id(client):
    """Only ASCII digits form valid IDs, in paths and query parameters.

    Expected: 404 for the path ID and 400 for the query parameter.
    """
    create_ok(client)
    assert client.get("/api/bookings/\u0661").status_code == 404
    response = client.get(f"/api/availability?date={TUESDAY}&barber_id=\u0661")
    assert response.status_code == 400


def test_lone_surrogates_in_text_are_rejected(client):
    """JSON can encode unpaired surrogates, but they cannot be stored as UTF-8.

    Expected: 400 validation_error instead of a UnicodeEncodeError/500.
    """
    response = post_booking(client, customer_name="\ud800\ud800")
    assert response.status_code == 400
    assert "customer_name" in {d["field"] for d in response.get_json()["error"]["details"]}
