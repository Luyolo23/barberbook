from flask import Blueprint, jsonify

from ..database import get_db

bp = Blueprint("health", __name__, url_prefix="/api")


@bp.get("/health")
def health():
    get_db().execute("SELECT 1").fetchone()  # proves the database is reachable
    return jsonify({"data": {"status": "ok", "database": "ok"}})
