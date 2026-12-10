"""Central configuration: business rules and environment-driven settings."""
import os

# All dates/times in the API are local business time in this timezone.
TIMEZONE = "Africa/Johannesburg"

# Business schedule: Monday=0 ... Sunday=6. Sunday is closed.
OPEN_WEEKDAYS = (0, 1, 2, 3, 4, 5)
OPENING_MINUTES = 8 * 60   # 08:00
CLOSING_MINUTES = 17 * 60  # 17:00
SLOT_INTERVAL_MINUTES = 30

# Requests are small JSON documents; cap the body size so a client cannot make
# the server buffer an unbounded amount of data.
MAX_REQUEST_BYTES = 64 * 1024

STATUS_CONFIRMED = "CONFIRMED"
STATUS_CANCELLED = "CANCELLED"


def get_database_path() -> str:
    """Database file location; override with BARBERBOOK_DB."""
    return os.environ.get("BARBERBOOK_DB", "barberbook.db")


def get_cors_origins() -> str:
    """Allowed browser origins for the API.

    The Vercel frontend is on a different origin than the API, so the API must
    send CORS headers. Defaults to "*" (safe here because the API uses no
    cookies or credentials). Set BARBERBOOK_CORS_ORIGINS to a comma-separated
    allowlist to lock it down, e.g. "https://barberbook.vercel.app".
    """
    return os.environ.get("BARBERBOOK_CORS_ORIGINS", "*")
