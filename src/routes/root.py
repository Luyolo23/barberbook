"""Root route: serve the React frontend when built, otherwise an API index."""
import os

from flask import Blueprint, abort, current_app, jsonify, send_from_directory

bp = Blueprint("root", __name__)


def _dist_dir():
    return current_app.config.get("FRONTEND_DIST")


def _has_frontend():
    dist = _dist_dir()
    return bool(dist) and os.path.isfile(os.path.join(dist, "index.html"))


def _api_index():
    return jsonify({"data": {
        "name": "BarberBook API",
        "description": "REST API for booking barber appointments.",
        "health": "/api/health",
        "frontend": "Run `cd frontend && npm install && npm run build` to serve the web app here.",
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


@bp.get("/")
def index():
    if _has_frontend():
        return send_from_directory(_dist_dir(), "index.html")
    return _api_index()


@bp.get("/assets/<path:filename>")
def assets(filename):
    dist = _dist_dir()
    if not dist:
        abort(404)
    # Vite fingerprints asset filenames, so they can be cached for a long time.
    return send_from_directory(os.path.join(dist, "assets"), filename, max_age=31536000)


@bp.get("/favicon.svg")
def favicon():
    dist = _dist_dir()
    if not dist:
        abort(404)
    return send_from_directory(dist, "favicon.svg")
