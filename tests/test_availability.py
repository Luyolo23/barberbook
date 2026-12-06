import pytest
from datetime import datetime

from tests.helpers import (HAIRCUT, HAIRCUT_BEARD, HAIRCUT_WASH, BEARD_TRIM, SUNDAY, TODAY, TUESDAY,
                           TZ, create_ok, set_active, slots)


def test_availability_lists_every_barber_and_service(client):
    """Availability returns one entry per active barber and active service.

    Expected: 3 barbers x 4 services = 12 entries.
    """
    data = client.get(f"/api/availability?date={TUESDAY}").get_json()["data"]
    assert data["is_open"] is True and len(data["availability"]) == 12


@pytest.mark.parametrize("service_id,count,first,last", [
    (HAIRCUT, 18, "08:00", "16:30"),
    (HAIRCUT_BEARD, 17, "08:00", "16:00"),   # 16:30 + 45 min would end 17:15
    (BEARD_TRIM, 18, "08:00", "16:30"),
    (HAIRCUT_WASH, 17, "08:00", "16:00"),
])
def test_availability_respects_working_hours_and_duration(client, service_id, count, first, last):
    """Start times respect opening hours and the service duration.

    Expected: slots on the 30-minute grid, last slot ends no later than 17:00.
    """
    result = slots(client, TUESDAY, 1, service_id)
    assert (len(result), result[0], result[-1]) == (count, first, last)


def test_availability_sunday_is_closed(client):
    """Sundays have no availability.

    Expected: is_open false and an empty list.
    """
    data = client.get(f"/api/availability?date={SUNDAY}").get_json()["data"]
    assert data["is_open"] is False and data["availability"] == []


def test_availability_removes_overlapping_slots_for_that_barber_only(client):
    """A booking removes exactly the overlapping starts, only for its barber.

    Expected: with a 10:00-11:00 booking for barber 1, haircut starts 10:00 and 10:30 vanish
    while 09:30 and 11:00 remain; barber 2 is unaffected.
    """
    create_ok(client, service_id=HAIRCUT_WASH, start_time="10:00", barber_id=1)
    barber1 = slots(client, TUESDAY, 1, HAIRCUT)
    assert "10:00" not in barber1 and "10:30" not in barber1
    assert "09:30" in barber1 and "11:00" in barber1
    assert "10:00" in slots(client, TUESDAY, 2, HAIRCUT)


def test_availability_accounts_for_new_service_duration(client):
    """Longer services are excluded when they would run into a booking.

    Expected: with a booking at 10:00, a 60-minute service cannot start at 09:30 but can at 09:00.
    """
    create_ok(client, start_time="10:00")
    result = slots(client, TUESDAY, 1, HAIRCUT_WASH)
    assert "09:30" not in result and "09:00" in result and "10:30" in result


def test_cancelled_booking_does_not_block_availability(client):
    """Cancelling a booking makes its slots available again.

    Expected: 10:00 missing while booked, present after cancellation.
    """
    booking = create_ok(client, start_time="10:00")
    assert "10:00" not in slots(client, TUESDAY, 1, HAIRCUT)
    client.patch(f"/api/bookings/{booking['id']}/cancel")
    assert "10:00" in slots(client, TUESDAY, 1, HAIRCUT)


def test_availability_excludes_past_slots_today(app, client):
    """Slots that have already started today are not offered.

    Expected: at 10:10 the first haircut slot today is 10:30.
    """
    app.config["CLOCK"] = lambda: datetime(2026, 12, 7, 10, 10, tzinfo=TZ)
    assert slots(client, TODAY, 1, HAIRCUT)[0] == "10:30"


def test_availability_hides_inactive_barbers_and_services(app, client):
    """Inactive barbers and services do not appear.

    Expected: 2 active barbers x 3 active services = 6 entries.
    """
    set_active(app, "barbers", 3, False)
    set_active(app, "services", 4, False)
    data = client.get(f"/api/availability?date={TUESDAY}").get_json()["data"]
    assert len(data["availability"]) == 6


@pytest.mark.parametrize("query", ["", "?date=2026-02-30", "?date=nonsense",
                                   f"?date={TUESDAY}&barber_id=x"])
def test_availability_validates_query(client, query):
    """Availability requires a valid date and valid optional filters.

    Expected: 400 validation_error.
    """
    response = client.get(f"/api/availability{query}")
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "validation_error"
