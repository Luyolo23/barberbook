from flask import Blueprint, current_app, jsonify, request

from ..database import get_db
from ..services import availability_service
from ..utils.validators import validate_date_param, validate_optional_id_param

bp = Blueprint("availability", __name__, url_prefix="/api")


@bp.get("/availability")
def get_availability():
    day = validate_date_param(request.args.get("date"))
    barber_id = validate_optional_id_param(request.args.get("barber_id"), "barber_id")
    service_id = validate_optional_id_param(request.args.get("service_id"), "service_id")
    result = availability_service.get_availability(
        get_db(), day, current_app.config["CLOCK"](), barber_id, service_id)
    return jsonify({"data": result})
