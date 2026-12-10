from flask import Blueprint, jsonify

from ..database import get_db
from ..services import booking_service

bp = Blueprint("services", __name__, url_prefix="/api")


@bp.get("/services")
def list_services():
    return jsonify({"data": booking_service.list_services(get_db())})
