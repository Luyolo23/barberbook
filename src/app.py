"""Flask application factory and error handling."""
import logging
import os
import sqlite3

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from . import config, database
from .errors import ApiError
from .routes import availability, bookings, health, root, services
from .utils.timeutils import now_local

logger = logging.getLogger("barberbook")

# `npm run build` puts the compiled React app here; Flask serves it at `/`.
FRONTEND_DIST = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "dist")


def _error_response(status, code, message, details=None, headers=None):
    body = {"error": {"code": code, "message": message, "details": details or []}}
    response = jsonify(body)
    if headers:
        response.headers.update(headers)
    return response, status


def create_app(test_config=None):
    app = Flask(__name__)
    app.json.sort_keys = False
    app.config.update(DATABASE=config.get_database_path(),
                      CLOCK=now_local,
                      MAX_CONTENT_LENGTH=config.MAX_REQUEST_BYTES,
                      CORS_ORIGINS=config.get_cors_origins(),
                      FRONTEND_DIST=FRONTEND_DIST)
    if test_config:
        app.config.update(test_config)

    database.init_db(app.config["DATABASE"])  # idempotent: creates schema and seeds once
    database.init_app(app)

    for module in (root, health, services, availability, bookings):
        app.register_blueprint(module.bp)

    @app.after_request
    def add_cors_headers(response):
        allowed = app.config.get("CORS_ORIGINS", "*")
        if allowed == "*":
            response.headers["Access-Control-Allow-Origin"] = "*"
        else:
            origin = request.headers.get("Origin")
            allowlist = [item.strip() for item in allowed.split(",") if item.strip()]
            if origin and origin in allowlist:
                response.headers["Access-Control-Allow-Origin"] = origin
                response.headers.add("Vary", "Origin")
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        return response

    @app.errorhandler(ApiError)
    def handle_api_error(err):
        return _error_response(err.status_code, err.code, err.message, err.details)

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        code = err.name.lower().replace(" ", "_")
        # RFC 9110 requires Allow on 405 responses; keep it when replacing the body.
        headers = None
        if err.code == 405 and getattr(err, "valid_methods", None):
            headers = {"Allow": ", ".join(err.valid_methods)}
        return _error_response(err.code, code, err.description, headers=headers)

    @app.errorhandler(sqlite3.OperationalError)
    def handle_db_error(err):
        message = str(err).lower()
        if "locked" in message or "busy" in message:
            logger.warning("Database busy: %s", err)
            return _error_response(503, "service_unavailable",
                                   "The service is busy. Please retry shortly.")
        # A schema/IO problem is a server fault, not temporary contention.
        logger.exception("Database operational error: %s", err)
        return _error_response(500, "internal_error", "An unexpected error occurred.")

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        logger.exception("Unhandled error: %s", err)
        return _error_response(500, "internal_error", "An unexpected error occurred.")

    return app


if __name__ == "__main__":
    create_app().run(host=os.environ.get("BARBERBOOK_HOST", "127.0.0.1"),
                     port=int(os.environ.get("BARBERBOOK_PORT", "5000")))
