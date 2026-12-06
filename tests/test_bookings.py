import sqlite3
from concurrent.futures import ThreadPoolExecutor

import pytest

from tests.helpers import (HAIRCUT, HAIRCUT_BEARD, HAIRCUT_WASH, SUNDAY, TODAY, TUESDAY,
                           WEDNESDAY, YESTERDAY, booking_payload, create_ok, post_booking,
                           set_active)


# ---------------- creation ----------------

def test_create_booking_success(client):
    """A valid booking is created and the end time is calculated from the service duration.

    Expected: 201, status CONFIRMED, start 10:00, end 10:30 for a 30-minute haircut.
    """
    response = post_booking(client)
    assert response.status_code == 201
    data = response.get_json()["data"]
    assert (data["start_time"], data["end_time"], data["status"]) == ("10:00", "10:30", "CONFIRMED")
    assert data["service_name"] == "Haircut" and data["price"] == 120


def test_end_time_uses_each_service_duration(client):
    """End time follows the selected service (45 and 60 minute services).

    Expected: 09:00 + 45 min = 09:45 and 11:00 + 60 min = 12:00.
    """
    assert create_ok(client, service_id=HAIRCUT_BEARD, start_time="09:00")["end_time"] == "09:45"
    assert create_ok(client, service_id=HAIRCUT_WASH, start_time="11:00")["end_time"] == "12:00"


def test_create_booking_missing_fields(client):
    """An empty JSON object lists every missing required field.

    Expected: 400 validation_error with a detail for each of the six required fields.
    """
    response = client.post("/api/bookings", json={})
    assert response.status_code == 400
    error = response.get_json()["error"]
    assert error["code"] == "validation_error"
    assert {d["field"] for d in error["details"]} == {
        "customer_name", "customer_phone", "service_id", "barber_id", "booking_date", "start_time"}


def test_create_booking_malformed_json(client):
    """Malformed JSON is rejected without a server error.

    Expected: 400 with code malformed_json.
    """
    response = client.post("/api/bookings", data="{not json", content_type="application/json")
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "malformed_json"


@pytest.mark.parametrize("field,value", [
    ("customer_phone", "abc"), ("customer_phone", "123"),
    ("booking_date", "2026-13-40"), ("booking_date", "08-12-2026"),
    ("start_time", "25:00"), ("start_time", "9am"),
    ("service_id", "1"), ("barber_id", 0), ("customer_name", " "),
])
def test_create_booking_rejects_bad_formats(client, field, value):
    """Badly formatted field values are rejected with a field-specific message.

    Expected: 400 validation_error naming the offending field.
    """
    response = post_booking(client, **{field: value})
    assert response.status_code == 400
    assert field in {d["field"] for d in response.get_json()["error"]["details"]}


def test_create_booking_invalid_service_id(client):
    """A service ID that does not exist is rejected.

    Expected: 422 with code invalid_service.
    """
    response = post_booking(client, service_id=999)
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "invalid_service"


def test_create_booking_invalid_barber_id(client):
    """A barber ID that does not exist is rejected.

    Expected: 422 with code invalid_barber.
    """
    response = post_booking(client, barber_id=999)
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "invalid_barber"


def test_create_booking_inactive_service_or_barber(app, client):
    """Inactive services and barbers cannot be booked.

    Expected: 422 inactive_service, then 422 inactive_barber.
    """
    set_active(app, "services", HAIRCUT, False)
    assert post_booking(client).get_json()["error"]["code"] == "inactive_service"
    set_active(app, "services", HAIRCUT, True)
    set_active(app, "barbers", 1, False)
    assert post_booking(client).get_json()["error"]["code"] == "inactive_barber"


def test_create_booking_in_past_date(client):
    """A booking on a past date is rejected.

    Expected: 422 with code booking_in_past.
    """
    response = post_booking(client, booking_date=YESTERDAY)
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "booking_in_past"


def test_create_booking_earlier_today_is_past(client, app):
    """A slot earlier today (already elapsed) is rejected, a later one is allowed.

    Expected: with the clock at 10:10, 10:00 is 422 and 10:30 is 201.
    """
    from datetime import datetime
    from tests.helpers import TZ
    app.config["CLOCK"] = lambda: datetime(2026, 12, 7, 10, 10, tzinfo=TZ)
    assert post_booking(client, booking_date=TODAY, start_time="10:00").status_code == 422
    assert post_booking(client, booking_date=TODAY, start_time="10:30").status_code == 201


@pytest.mark.parametrize("service_id,start", [
    (HAIRCUT, "07:30"),        # before opening
    (HAIRCUT, "17:00"),        # at closing time
    (HAIRCUT_WASH, "16:30"),   # would end 17:30
])
def test_create_booking_outside_business_hours(client, service_id, start):
    """Appointments must fit entirely within 08:00 to 17:00.

    Expected: 422 with code outside_business_hours.
    """
    response = post_booking(client, service_id=service_id, start_time=start)
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "outside_business_hours"


def test_booking_may_end_exactly_at_closing(client):
    """An appointment ending exactly at 17:00 is allowed.

    Expected: 201 for a 60-minute service starting at 16:00.
    """
    assert create_ok(client, service_id=HAIRCUT_WASH, start_time="16:00")["end_time"] == "17:00"


def test_create_booking_on_sunday_rejected(client):
    """The shop is closed on Sundays.

    Expected: 422 with code outside_business_hours.
    """
    response = post_booking(client, booking_date=SUNDAY)
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "outside_business_hours"


def test_create_booking_start_must_be_on_30_minute_grid(client):
    """Start times must be on a 30-minute interval.

    Expected: 422 with code invalid_start_interval for 10:15.
    """
    response = post_booking(client, start_time="10:15")
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "invalid_start_interval"


# ---------------- double booking / overlap ----------------

def test_double_booking_identical_time_rejected(client):
    """The same barber cannot be booked twice at the identical time.

    Expected: second request returns 409 slot_unavailable.
    """
    create_ok(client)
    response = post_booking(client, customer_name="Another Customer")
    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "slot_unavailable"


def test_overlap_new_starts_inside_existing(client):
    """A booking starting during an existing longer booking is rejected.

    Expected: 60-min booking at 10:00; a haircut at 10:30 returns 409.
    """
    create_ok(client, service_id=HAIRCUT_WASH, start_time="10:00")
    assert post_booking(client, start_time="10:30").status_code == 409


def test_overlap_new_ends_inside_existing(client):
    """A booking that starts earlier but runs into an existing one is rejected.

    Expected: existing 10:00 to 10:30; a 60-min booking at 09:30 returns 409.
    """
    create_ok(client, start_time="10:00")
    assert post_booking(client, service_id=HAIRCUT_WASH, start_time="09:30").status_code == 409


def test_overlap_new_contains_existing(client):
    """A long booking that fully surrounds an existing one is rejected.

    Expected: existing 10:30 to 11:00; a 60-min booking at 10:00 returns 409.
    """
    create_ok(client, start_time="10:30")
    assert post_booking(client, service_id=HAIRCUT_WASH, start_time="10:00").status_code == 409


def test_back_to_back_bookings_allowed(client):
    """Appointments that touch end-to-start do not overlap.

    Expected: 10:00 to 10:30, then 10:30 to 11:00 and 09:30 to 10:00 all return 201.
    """
    create_ok(client, start_time="10:00")
    assert post_booking(client, start_time="10:30").status_code == 201
    assert post_booking(client, start_time="09:30").status_code == 201


def test_different_barbers_same_time_allowed(client):
    """Two different barbers may have appointments at the same time.

    Expected: both bookings return 201.
    """
    create_ok(client, barber_id=1)
    assert post_booking(client, barber_id=2).status_code == 201


def test_same_barber_different_day_allowed(client):
    """Same barber and time on a different date is not a conflict.

    Expected: 201.
    """
    create_ok(client, booking_date=TUESDAY)
    assert post_booking(client, booking_date=WEDNESDAY).status_code == 201


def test_concurrent_requests_cannot_double_book(app):
    """Simultaneous requests for one slot result in exactly one booking.

    Expected: eight parallel requests give one 201 and seven 409; one row in the database.
    """
    def attempt(i):
        return app.test_client().post(
            "/api/bookings", json=booking_payload(customer_name=f"Customer {i}")).status_code

    with ThreadPoolExecutor(max_workers=8) as pool:
        codes = list(pool.map(attempt, range(8)))
    assert sorted(codes) == [201] + [409] * 7
    conn = sqlite3.connect(app.config["DATABASE"])
    assert conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 1
    conn.close()


# ---------------- retrieval ----------------

def test_get_booking_by_id(client):
    """A booking can be retrieved by ID.

    Expected: 200 with the same booking data.
    """
    created = create_ok(client)
    response = client.get(f"/api/bookings/{created['id']}")
    assert response.status_code == 200
    assert response.get_json()["data"] == created


@pytest.mark.parametrize("path", ["/api/bookings/9999", "/api/bookings/abc", "/api/bookings/0",
                                  "/api/bookings/-1"])
def test_get_invalid_booking_id_returns_404(client, path):
    """Unknown or non-numeric booking IDs give a clear 404.

    Expected: 404 with code booking_not_found.
    """
    response = client.get(path)
    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == "booking_not_found"


def test_list_bookings_for_date(client):
    """Listing by date returns only that date's bookings, ordered by start time.

    Expected: two Tuesday bookings in time order; Wednesday is empty.
    """
    create_ok(client, start_time="11:00")
    create_ok(client, start_time="09:00")
    create_ok(client, booking_date=WEDNESDAY)
    data = client.get(f"/api/bookings?date={TUESDAY}").get_json()["data"]
    assert [b["start_time"] for b in data] == ["09:00", "11:00"]


def test_list_bookings_requires_valid_date(client):
    """The date query parameter is required and validated.

    Expected: 400 when missing and 400 when malformed.
    """
    assert client.get("/api/bookings").status_code == 400
    assert client.get("/api/bookings?date=tomorrow").status_code == 400


# ---------------- cancellation ----------------

def test_cancel_booking_success(client):
    """Cancelling a booking sets its status to CANCELLED.

    Expected: 200 with status CANCELLED; GET shows the same status.
    """
    booking = create_ok(client)
    response = client.patch(f"/api/bookings/{booking['id']}/cancel")
    assert response.status_code == 200
    assert response.get_json()["data"]["status"] == "CANCELLED"
    assert client.get(f"/api/bookings/{booking['id']}").get_json()["data"]["status"] == "CANCELLED"


def test_cancelled_booking_frees_the_slot(client):
    """A cancelled booking no longer blocks the slot.

    Expected: rebooking the same barber and time after cancelling returns 201.
    """
    booking = create_ok(client)
    client.patch(f"/api/bookings/{booking['id']}/cancel")
    assert post_booking(client).status_code == 201


def test_cancel_twice_returns_conflict(client):
    """Cancelling an already cancelled booking is reported clearly.

    Expected: first 200, second 409 booking_cancelled.
    """
    booking = create_ok(client)
    assert client.patch(f"/api/bookings/{booking['id']}/cancel").status_code == 200
    second = client.patch(f"/api/bookings/{booking['id']}/cancel")
    assert second.status_code == 409 and second.get_json()["error"]["code"] == "booking_cancelled"


def test_cancel_unknown_booking_returns_404(client):
    """Cancelling a booking that does not exist gives 404.

    Expected: 404 booking_not_found.
    """
    assert client.patch("/api/bookings/9999/cancel").status_code == 404


# ---------------- rescheduling ----------------

def test_reschedule_success(client):
    """Rescheduling updates date, start and end time.

    Expected: 200, booking now Wednesday 14:00 to 14:30, still CONFIRMED.
    """
    booking = create_ok(client)
    response = client.patch(f"/api/bookings/{booking['id']}",
                            json={"booking_date": WEDNESDAY, "start_time": "14:00"})
    data = response.get_json()["data"]
    assert response.status_code == 200
    assert (data["booking_date"], data["start_time"], data["end_time"], data["status"]) == \
        (WEDNESDAY, "14:00", "14:30", "CONFIRMED")


def test_reschedule_start_time_only_keeps_date(client):
    """Only the supplied fields change when rescheduling.

    Expected: date stays Tuesday, start becomes 12:00.
    """
    booking = create_ok(client)
    data = client.patch(f"/api/bookings/{booking['id']}", json={"start_time": "12:00"}).get_json()["data"]
    assert (data["booking_date"], data["start_time"]) == (TUESDAY, "12:00")


def test_reschedule_into_occupied_slot_rejected(client):
    """A booking cannot be moved into another booking's slot.

    Expected: 409 slot_unavailable and the original booking is unchanged.
    """
    create_ok(client, start_time="11:00")
    mine = create_ok(client, start_time="09:00")
    response = client.patch(f"/api/bookings/{mine['id']}", json={"start_time": "11:00"})
    assert response.status_code == 409
    assert client.get(f"/api/bookings/{mine['id']}").get_json()["data"]["start_time"] == "09:00"


def test_reschedule_overlapping_own_slot_allowed(client):
    """A booking never conflicts with itself when rescheduled.

    Expected: a 60-minute booking at 10:00 can move to 10:30 (200).
    """
    booking = create_ok(client, service_id=HAIRCUT_WASH, start_time="10:00")
    response = client.patch(f"/api/bookings/{booking['id']}", json={"start_time": "10:30"})
    assert response.status_code == 200 and response.get_json()["data"]["end_time"] == "11:30"


def test_reschedule_into_slot_freed_by_cancellation(client):
    """A cancelled booking's slot can be used by a reschedule.

    Expected: 200 when moving into a cancelled booking's time.
    """
    other = create_ok(client, start_time="11:00")
    client.patch(f"/api/bookings/{other['id']}/cancel")
    mine = create_ok(client, start_time="09:00")
    assert client.patch(f"/api/bookings/{mine['id']}", json={"start_time": "11:00"}).status_code == 200


@pytest.mark.parametrize("changes,code", [
    ({"booking_date": YESTERDAY}, "booking_in_past"),
    ({"start_time": "07:00"}, "outside_business_hours"),
    ({"booking_date": SUNDAY}, "outside_business_hours"),
    ({"start_time": "10:15"}, "invalid_start_interval"),
])
def test_reschedule_applies_creation_rules(client, changes, code):
    """Rescheduling enforces the same rules as creating a booking.

    Expected: 422 with the matching business rule code.
    """
    booking = create_ok(client)
    response = client.patch(f"/api/bookings/{booking['id']}", json=changes)
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == code


def test_reschedule_cancelled_booking_rejected(client):
    """Cancelled bookings cannot be rescheduled.

    Expected: 409 booking_cancelled.
    """
    booking = create_ok(client)
    client.patch(f"/api/bookings/{booking['id']}/cancel")
    response = client.patch(f"/api/bookings/{booking['id']}", json={"start_time": "12:00"})
    assert response.status_code == 409


def test_reschedule_validation_and_unknown_id(client):
    """Empty or invalid reschedule payloads and unknown IDs are handled.

    Expected: 400 for an empty body, 400 for a bad time, 404 for an unknown ID.
    """
    booking = create_ok(client)
    assert client.patch(f"/api/bookings/{booking['id']}", json={}).status_code == 400
    assert client.patch(f"/api/bookings/{booking['id']}", json={"start_time": "noon"}).status_code == 400
    assert client.patch("/api/bookings/9999", json={"start_time": "12:00"}).status_code == 404
