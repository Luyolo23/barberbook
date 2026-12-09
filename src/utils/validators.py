"""Input validation. Returns cleaned values or raises ValidationError / NotFoundError."""
import json
import re
from datetime import date

from ..errors import NotFoundError, ValidationError

# Use [0-9] rather than \d: Python's \d also matches non-ASCII decimal digits,
# which would let values like "1٠:00" or Arabic-Indic phone numbers get stored.
_DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
_TIME_RE = re.compile(r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
_PHONE_RE = re.compile(r"^\+?[0-9]{9,15}$")
_ID_RE = re.compile(r"^[0-9]{1,19}$")

# SQLite INTEGER is a signed 64-bit value. Larger values raise OverflowError
# when bound to a statement, so reject them as invalid input instead of crashing.
MAX_ID = 2**63 - 1


def _detail(field, message):
    return {"field": field, "message": message}


def _check_utf8(value):
    """Reject lone surrogates, which JSON allows but SQLite/UTF-8 cannot store."""
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("contains invalid Unicode characters") from None


# ---- single-value parsers (raise ValueError with a user-facing message) ----

def parse_name(value):
    if not isinstance(value, str) or not 2 <= len(value.strip()) <= 100:
        raise ValueError("must be text between 2 and 100 characters")
    _check_utf8(value)
    return value.strip()


def parse_phone(value):
    if not isinstance(value, str):
        raise ValueError("must be text, e.g. 0821234567 or +27821234567")
    cleaned = re.sub(r"[\s\-()]", "", value)
    if not _PHONE_RE.match(cleaned):
        raise ValueError("must contain 9 to 15 digits, optionally starting with +")
    return cleaned


def parse_id(value):
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= MAX_ID:
        raise ValueError("must be a positive integer")
    return value


def parse_iso_date(value):
    if not isinstance(value, str) or not _DATE_RE.match(value):
        raise ValueError("must be a valid date in YYYY-MM-DD format")
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise ValueError("must be a real calendar date in YYYY-MM-DD format") from None


def parse_time(value):
    if not isinstance(value, str) or not _TIME_RE.match(value):
        raise ValueError("must be a valid 24-hour time in HH:MM format")
    return value


def _collect(payload, fields, required):
    cleaned, errors = {}, []
    for field, parser in fields:
        if payload.get(field) is None:
            if required:
                errors.append(_detail(field, "is required"))
            continue
        try:
            cleaned[field] = parser(payload[field])
        except ValueError as exc:
            errors.append(_detail(field, str(exc)))
    return cleaned, errors


# ---- request-level validators ----

def read_json_object(raw_body):
    """Parse a request body that must be a JSON object."""
    try:
        payload = json.loads(raw_body or b"")
    except (ValueError, UnicodeDecodeError, RecursionError):
        # RecursionError is raised for pathologically nested JSON; it is a
        # malformed request, not an internal server error.
        raise ValidationError("Request body must be valid JSON.", code="malformed_json") from None
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.", code="malformed_json")
    return payload


def validate_booking_payload(payload):
    fields = [
        ("customer_name", parse_name),
        ("customer_phone", parse_phone),
        ("service_id", parse_id),
        ("barber_id", parse_id),
        ("booking_date", parse_iso_date),
        ("start_time", parse_time),
    ]
    cleaned, errors = _collect(payload, fields, required=True)
    if errors:
        raise ValidationError("Invalid booking data.", details=errors)
    return cleaned


def validate_reschedule_payload(payload):
    fields = [("booking_date", parse_iso_date), ("start_time", parse_time)]
    cleaned, errors = _collect(payload, fields, required=False)
    if not errors and not cleaned:
        errors.append(_detail("booking_date", "provide booking_date and/or start_time"))
    if errors:
        raise ValidationError("Invalid reschedule data.", details=errors)
    return cleaned


def validate_date_param(value, field="date"):
    """Validate a required YYYY-MM-DD query parameter and return a date object."""
    if value is None:
        raise ValidationError(f"Query parameter '{field}' is required (YYYY-MM-DD).",
                              details=[_detail(field, "is required")])
    try:
        return date.fromisoformat(parse_iso_date(value))
    except ValueError as exc:
        raise ValidationError(f"Invalid '{field}' parameter.",
                              details=[_detail(field, str(exc))]) from None


def validate_optional_id_param(value, field):
    if value is None:
        return None
    if not _ID_RE.match(value) or not 1 <= int(value) <= MAX_ID:
        raise ValidationError(f"Invalid '{field}' parameter.",
                              details=[_detail(field, "must be a positive integer")])
    return int(value)


def parse_booking_id(raw):
    """Path IDs that are not positive integers can never exist, so they are 404s."""
    if not _ID_RE.match(raw) or not 1 <= int(raw) <= MAX_ID:
        raise NotFoundError(f"Booking '{raw}' not found.", code="booking_not_found")
    return int(raw)
