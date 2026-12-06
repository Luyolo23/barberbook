"""Booking business logic. Routes call these functions; they never touch SQL directly."""
from datetime import date

from ..config import STATUS_CANCELLED, STATUS_CONFIRMED
from ..database import immediate_transaction
from ..errors import BusinessRuleError, ConflictError, NotFoundError
from ..utils.validators import parse_booking_id
from . import schedule

_BOOKING_SELECT = """
    SELECT b.id, b.customer_name, b.customer_phone,
           b.service_id, s.name AS service_name, s.price,
           b.barber_id, br.name AS barber_name,
           b.booking_date, b.start_time, b.end_time, b.status,
           b.created_at, b.updated_at
    FROM bookings b
    JOIN services s  ON s.id  = b.service_id
    JOIN barbers  br ON br.id = b.barber_id
"""


def list_services(conn):
    rows = conn.execute(
        "SELECT id, name, duration_minutes, price FROM services WHERE is_active = 1 ORDER BY id"
    ).fetchall()
    return [dict(r) for r in rows]


def _fetch_booking(conn, booking_id):
    row = conn.execute(_BOOKING_SELECT + " WHERE b.id = ?", (booking_id,)).fetchone()
    if row is None:
        raise NotFoundError(f"Booking {booking_id} not found.", code="booking_not_found")
    return dict(row)


def get_booking(conn, raw_id):
    return _fetch_booking(conn, parse_booking_id(str(raw_id)))


def list_bookings(conn, day):
    rows = conn.execute(
        _BOOKING_SELECT + " WHERE b.booking_date = ? ORDER BY b.start_time, b.barber_id, b.id",
        (day.isoformat(),),
    ).fetchall()
    return [dict(r) for r in rows]


def _get_active_service(conn, service_id):
    row = conn.execute("SELECT * FROM services WHERE id = ?", (service_id,)).fetchone()
    if row is None:
        raise BusinessRuleError(f"Service {service_id} does not exist.", code="invalid_service")
    if not row["is_active"]:
        raise BusinessRuleError(f"Service {service_id} is not currently offered.", code="inactive_service")
    return row


def _get_active_barber(conn, barber_id):
    row = conn.execute("SELECT * FROM barbers WHERE id = ?", (barber_id,)).fetchone()
    if row is None:
        raise BusinessRuleError(f"Barber {barber_id} does not exist.", code="invalid_barber")
    if not row["is_active"]:
        raise BusinessRuleError(f"Barber {barber_id} is not currently available.", code="inactive_barber")
    return row


def _assert_slot_free(conn, barber_id, day, start, end, exclude_booking_id=None):
    """Reject if a CONFIRMED booking for this barber overlaps [start, end).

    Uses existing_start < new_end AND new_start < existing_end. Cancelled bookings
    are ignored, and the booking being rescheduled is excluded so it cannot
    conflict with its own current slot. HH:MM strings compare correctly as text.
    """
    row = conn.execute(
        """SELECT id FROM bookings
           WHERE barber_id = ? AND booking_date = ? AND status = ?
             AND start_time < ? AND ? < end_time
             AND id != ?
           LIMIT 1""",
        (barber_id, day.isoformat(), STATUS_CONFIRMED,
         schedule.minutes_to_hhmm(end), schedule.minutes_to_hhmm(start),
         exclude_booking_id if exclude_booking_id is not None else -1),
    ).fetchone()
    if row is not None:
        raise ConflictError("That barber already has an appointment overlapping this time.",
                            code="slot_unavailable")


def create_booking(conn, data, now):
    day = date.fromisoformat(data["booking_date"])
    start = schedule.hhmm_to_minutes(data["start_time"])

    # The write lock is taken first, so validation reads and the insert are one atomic unit.
    with immediate_transaction(conn):
        service = _get_active_service(conn, data["service_id"])
        _get_active_barber(conn, data["barber_id"])
        end = start + service["duration_minutes"]
        schedule.validate_slot(day, start, service["duration_minutes"], now)
        _assert_slot_free(conn, data["barber_id"], day, start, end)

        stamp = now.isoformat(timespec="seconds")
        cursor = conn.execute(
            """INSERT INTO bookings (customer_name, customer_phone, service_id, barber_id,
                   booking_date, start_time, end_time, status, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (data["customer_name"], data["customer_phone"], data["service_id"], data["barber_id"],
             day.isoformat(), schedule.minutes_to_hhmm(start), schedule.minutes_to_hhmm(end),
             STATUS_CONFIRMED, stamp, stamp),
        )
        booking_id = cursor.lastrowid
    return _fetch_booking(conn, booking_id)


def reschedule_booking(conn, raw_id, changes, now):
    booking_id = parse_booking_id(str(raw_id))
    with immediate_transaction(conn):
        current = _fetch_booking(conn, booking_id)
        if current["status"] == STATUS_CANCELLED:
            raise ConflictError("A cancelled booking cannot be rescheduled.", code="booking_cancelled")

        # Same validation as creation, applied to the new date/time.
        service = _get_active_service(conn, current["service_id"])
        _get_active_barber(conn, current["barber_id"])
        day = date.fromisoformat(changes.get("booking_date", current["booking_date"]))
        start = schedule.hhmm_to_minutes(changes.get("start_time", current["start_time"]))
        end = start + service["duration_minutes"]
        schedule.validate_slot(day, start, service["duration_minutes"], now)
        _assert_slot_free(conn, current["barber_id"], day, start, end, exclude_booking_id=booking_id)

        conn.execute(
            "UPDATE bookings SET booking_date = ?, start_time = ?, end_time = ?, updated_at = ? WHERE id = ?",
            (day.isoformat(), schedule.minutes_to_hhmm(start), schedule.minutes_to_hhmm(end),
             now.isoformat(timespec="seconds"), booking_id),
        )
    return _fetch_booking(conn, booking_id)


def cancel_booking(conn, raw_id, now):
    booking_id = parse_booking_id(str(raw_id))
    with immediate_transaction(conn):
        current = _fetch_booking(conn, booking_id)
        if current["status"] == STATUS_CANCELLED:
            raise ConflictError("Booking is already cancelled.", code="booking_cancelled")
        conn.execute("UPDATE bookings SET status = ?, updated_at = ? WHERE id = ?",
                     (STATUS_CANCELLED, now.isoformat(timespec="seconds"), booking_id))
    return _fetch_booking(conn, booking_id)
