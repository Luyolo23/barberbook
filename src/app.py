"""Flask application factory and error handling."""
import logging
import os
import sqlite3

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from . import config, database
from .errors import ApiError
from .routes import availability, bookings, health, services
from .utils.timeutils import now_local

logger = logging.getLogger("barberbook")


def _error_response(status, code, message, details=None):
    body = {"error": {"code": code, "message": message, "details": details or []}}
    return jsonify(body), status


def create_app(test_config=None):
    app = Flask(__name__)
    app.json.sort_keys = False
    app.config.update(DATABASE=config.get_database_path(), CLOCK=now_local)
    if test_config:
        app.config.update(test_config)

    database.init_db(app.config["DATABASE"])  # idempotent: creates schema and seeds once
    database.init_app(app)

    for module in (health, services, availability, bookings):
        app.register_blueprint(module.bp)

    @app.errorhandler(ApiError)
    def handle_api_error(err):
        return _error_response(err.status_code, err.code, err.message, err.details)

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        code = err.name.lower().replace(" ", "_")
        return _error_response(err.code, code, err.description)

    @app.errorhandler(sqlite3.OperationalError)
    def handle_db_busy(err):
        logger.error("Database operational error: %s", err)  # details stay in the log
        return _error_response(503, "service_unavailable",
                               "The service is busy. Please retry shortly.")

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        logger.exception("Unhandled error: %s", err)
        return _error_response(500, "internal_error", "An unexpected error occurred.")

    return app


if __name__ == "__main__":
    create_app().run(host=os.environ.get("BARBERBOOK_HOST", "127.0.0.1"),
                     port=int(os.environ.get("BARBERBOOK_PORT", "5000")))
