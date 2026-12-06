"""Local business time helpers."""
from datetime import datetime
from zoneinfo import ZoneInfo

from ..config import TIMEZONE


def now_local():
    """Current time in Africa/Johannesburg (timezone-aware)."""
    return datetime.now(ZoneInfo(TIMEZONE))
