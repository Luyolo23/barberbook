"""API landing page.

The Flask dev server prints its base URL (for example http://127.0.0.1:5000).
That URL previously returned a 404 because every route lives under /api. This
index makes the root useful and tells clients where to start.
"""
from flask import Blueprint, jsonify

bp = Blueprint("root", __name__)


@bp.get("/")
def index():
    return jsonify({"data": {
        "name": "BarberBook API",
        "description": "REST API for booking barber appointments.",
        "health": "/api/health",
        "endpoints": [
            {"method": "GET", "path": "/api/health",
             "description": "Health check (also verifies the database)"},
            {"method": "GET", "path": "/api/services",
             "description": "List active services"},
            {"method": "GET", "path": "/api/availability?date=YYYY-MM-DD",
             "description": "Available start times (optional barber_id, service_id)"},
            {"method": "POST", "path": "/api/bookings",
             "description": "Create a booking"},
            {"method": "GET", "path": "/api/bookings?date=YYYY-MM-DD",
             "description": "List bookings for a date"},
            {"method": "GET", "path": "/api/bookings/{id}",
             "description": "Retrieve a booking"},
            {"method": "PATCH", "path": "/api/bookings/{id}",
             "description": "Reschedule a booking"},
            {"method": "PATCH", "path": "/api/bookings/{id}/cancel",
             "description": "Cancel a booking"},
        ],
    }})
