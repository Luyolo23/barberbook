"""Shared constants and helpers for the test suite."""
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Africa/Johannesburg")
# The API clock is frozen so tests never depend on the real date.
FIXED_NOW = datetime(2026, 12, 7, 7, 0, tzinfo=TZ)  # Monday 07:00 local

TODAY = "2026-12-07"      # Monday (the frozen "today")
YESTERDAY = "2026-12-05"  # Saturday, in the past (a past open day)
TUESDAY = "2026-12-08"
WEDNESDAY = "2026-12-09"
SUNDAY = "2026-12-13"

HAIRCUT, HAIRCUT_BEARD, BEARD_TRIM, HAIRCUT_WASH = 1, 2, 3, 4


def booking_payload(**overrides):
    payload = {
        "customer_name": "Sibusiso Khumalo",
        "customer_phone": "0821234567",
        "service_id": HAIRCUT,
        "barber_id": 1,
        "booking_date": TUESDAY,
        "start_time": "10:00",
    }
    payload.update(overrides)
    return payload


def post_booking(client, **overrides):
    return client.post("/api/bookings", json=booking_payload(**overrides))


def create_ok(client, **overrides):
    response = post_booking(client, **overrides)
    assert response.status_code == 201, response.get_json()
    return response.get_json()["data"]


def set_active(app, table, row_id, active):
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.execute(f"UPDATE {table} SET is_active = ? WHERE id = ?", (int(active), row_id))
    conn.commit()
    conn.close()


def slots(client, date, barber_id, service_id):
    data = client.get(f"/api/availability?date={date}&barber_id={barber_id}&service_id={service_id}")
    return data.get_json()["data"]["availability"][0]["available_start_times"]
