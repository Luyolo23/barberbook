"""Availability calculation using the same overlap rule as booking creation."""
from ..config import STATUS_CONFIRMED
from . import schedule


def get_availability(conn, day, now, barber_id=None, service_id=None):
    """Available start times per active barber and active service on `day`."""
    result = {"date": day.isoformat(), "is_open": schedule.is_open_day(day), "availability": []}
    if not result["is_open"]:
        return result

    barbers = conn.execute("SELECT id, name FROM barbers WHERE is_active = 1 ORDER BY id").fetchall()
    services = conn.execute(
        "SELECT id, name, duration_minutes FROM services WHERE is_active = 1 ORDER BY id").fetchall()

    busy = {}  # barber_id -> [(start_min, end_min)] for CONFIRMED bookings only
    for row in conn.execute(
            "SELECT barber_id, start_time, end_time FROM bookings WHERE booking_date = ? AND status = ?",
            (day.isoformat(), STATUS_CONFIRMED)):
        busy.setdefault(row["barber_id"], []).append(
            (schedule.hhmm_to_minutes(row["start_time"]), schedule.hhmm_to_minutes(row["end_time"])))

    for barber in barbers:
        if barber_id is not None and barber["id"] != barber_id:
            continue
        for service in services:
            if service_id is not None and service["id"] != service_id:
                continue
            duration = service["duration_minutes"]
            starts = [
                schedule.minutes_to_hhmm(start)
                for start in schedule.candidate_starts()
                if schedule.fits_in_working_hours(start, duration)
                and schedule.is_in_future(day, start, now)
                and not any(schedule.intervals_overlap(b_start, b_end, start, start + duration)
                            for b_start, b_end in busy.get(barber["id"], []))
            ]
            result["availability"].append({
                "barber_id": barber["id"], "barber_name": barber["name"],
                "service_id": service["id"], "service_name": service["name"],
                "duration_minutes": duration, "available_start_times": starts,
            })
    return result
