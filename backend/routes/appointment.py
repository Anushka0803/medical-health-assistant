
from flask import Blueprint, request, jsonify

from backend.services.appointments.appointment_service import (
    book_appointment,
    get_appointments,
    update_appointment,
    cancel_appointment
)


appointment_bp = Blueprint("appointment", __name__)


# Book an appointment
@appointment_bp.route(
    "/api/patients/<int:patient_id>/appointments",
    methods=["POST"]
)
def create_appointment(patient_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "error": "Please provide valid JSON data."
            }), 400

        appointment = book_appointment(
            patient_id=patient_id,
            doctor_name=data.get("doctor_name"),
            appointment_date=data.get("appointment_date"),
            appointment_time=data.get("appointment_time"),
            reason=data.get("reason")
        )

        return jsonify({
            "message": "Appointment booked successfully.",
            "appointment": appointment
        }), 201

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Get all appointments of a patient
@appointment_bp.route(
    "/api/patients/<int:patient_id>/appointments",
    methods=["GET"]
)
def list_appointments(patient_id):
    try:
        appointments = get_appointments(patient_id)

        return jsonify({
            "patient_id": patient_id,
            "appointments": appointments
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Update an appointment
@appointment_bp.route(
    "/api/patients/<int:patient_id>/appointments/<int:appointment_id>",
    methods=["PUT"]
)
def edit_appointment(patient_id, appointment_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "error": "Please provide valid JSON data."
            }), 400

        appointment = update_appointment(
            patient_id,
            appointment_id,
            data
        )

        return jsonify({
            "message": "Appointment updated successfully.",
            "appointment": appointment
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Cancel an appointment
@appointment_bp.route(
    "/api/patients/<int:patient_id>/appointments/<int:appointment_id>",
    methods=["DELETE"]
)
def remove_appointment(patient_id, appointment_id):
    try:
        appointment = cancel_appointment(
            patient_id,
            appointment_id
        )

        return jsonify({
            "message": "Appointment cancelled successfully.",
            "appointment": appointment
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400
