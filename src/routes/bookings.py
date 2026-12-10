from flask import Blueprint, current_app, jsonify, request

from ..database import get_db
from ..services import booking_service
from ..utils.validators import (read_json_object, validate_booking_payload,
                                validate_date_param, validate_reschedule_payload)

bp = Blueprint("bookings", __name__, url_prefix="/api")


def _now():
    return current_app.config["CLOCK"]()


@bp.post("/bookings")
def create_booking():
    data = validate_booking_payload(read_json_object(request.get_data()))
    booking = booking_service.create_booking(get_db(), data, _now())
    return jsonify({"data": booking}), 201


@bp.get("/bookings")
def list_bookings():
    day = validate_date_param(request.args.get("date"))
    return jsonify({"data": booking_service.list_bookings(get_db(), day)})


@bp.get("/bookings/<booking_id>")
def get_booking(booking_id):
    return jsonify({"data": booking_service.get_booking(get_db(), booking_id)})


@bp.patch("/bookings/<booking_id>")
def reschedule_booking(booking_id):
    changes = validate_reschedule_payload(read_json_object(request.get_data()))
    return jsonify({"data": booking_service.reschedule_booking(get_db(), booking_id, changes, _now())})


@bp.patch("/bookings/<booking_id>/cancel")
def cancel_booking(booking_id):
    return jsonify({"data": booking_service.cancel_booking(get_db(), booking_id, _now())})
