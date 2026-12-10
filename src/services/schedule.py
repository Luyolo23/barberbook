"""Pure scheduling rules (no database access) shared by booking and availability."""
from datetime import datetime, time

from .. import config
from ..errors import BusinessRuleError


def minutes_to_hhmm(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def hhmm_to_minutes(value):
    hours, minutes = value.split(":")
    return int(hours) * 60 + int(minutes)


def is_open_day(day):
    return day.weekday() in config.OPEN_WEEKDAYS


def intervals_overlap(existing_start, existing_end, new_start, new_end):
    """Half-open interval overlap: existing_start < new_end AND new_start < existing_end.

    Back-to-back appointments (one ends exactly when the next starts) do not overlap.
    """
    return existing_start < new_end and new_start < existing_end


def fits_in_working_hours(start, duration):
    return start >= config.OPENING_MINUTES and start + duration <= config.CLOSING_MINUTES


def is_in_future(day, start, now):
    # Johannesburg has no DST, and `now` is already local, so compare naive local times.
    slot = datetime.combine(day, time(start // 60, start % 60))
    return slot > now.replace(tzinfo=None)


def candidate_starts():
    """Every legal start time (in minutes) on a 30-minute grid."""
    return range(config.OPENING_MINUTES, config.CLOSING_MINUTES, config.SLOT_INTERVAL_MINUTES)


def validate_slot(day, start, duration, now):
    """Raise BusinessRuleError unless the appointment is bookable in principle."""
    if not is_open_day(day):
        raise BusinessRuleError("The barbershop is closed on this day (open Monday to Saturday).",
                                code="outside_business_hours")
    if start % config.SLOT_INTERVAL_MINUTES != 0:
        raise BusinessRuleError(
            f"Start time must be on a {config.SLOT_INTERVAL_MINUTES}-minute interval (e.g. 09:00, 09:30).",
            code="invalid_start_interval")
    if not fits_in_working_hours(start, duration):
        raise BusinessRuleError(
            "Appointment must fit entirely within business hours (08:00 to 17:00).",
            code="outside_business_hours")
    if not is_in_future(day, start, now):
        raise BusinessRuleError("Appointments cannot be scheduled in the past.", code="booking_in_past")
