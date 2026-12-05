
from flask import Blueprint, request, jsonify

from backend.services.patient.patient_service import (
    get_patient_history,
    add_patient_details,
    add_allergies,
    add_medical_conditions,
    add_previous_surgeries,
    add_medical_history,
    update_patient_history
)

patient_bp = Blueprint("patient", __name__)


@patient_bp.route("/api/patients/<int:patient_id>", methods=["GET"])
def get_patient(patient_id):
    try:
        patient = get_patient_history(patient_id)
        return jsonify(patient), 200
    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@patient_bp.route("/api/patients/<int:patient_id>", methods=["POST"])
def create_patient(patient_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        patient = add_patient_details(
            patient_id,
            data.get("name"),
            data.get("age"),
            data.get("blood_group"),
            data.get("contact")
        )

        return jsonify({
            "message": "Patient details added successfully.",
            "patient": patient
        }), 201

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@patient_bp.route("/api/patients/<int:patient_id>/history", methods=["PUT"])
def update_history(patient_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        result = update_patient_history(patient_id, data)
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@patient_bp.route("/api/patients/<int:patient_id>/allergies", methods=["POST"])
def add_patient_allergies(patient_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        patient = add_allergies(patient_id, data.get("allergies"))
        return jsonify(patient), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@patient_bp.route("/api/patients/<int:patient_id>/conditions", methods=["POST"])
def add_patient_conditions(patient_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        patient = add_medical_conditions(
            patient_id, data.get("conditions")
        )
        return jsonify(patient), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@patient_bp.route("/api/patients/<int:patient_id>/surgeries", methods=["POST"])
def add_patient_surgeries(patient_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        patient = add_previous_surgeries(
            patient_id, data.get("surgeries")
        )
        return jsonify(patient), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@patient_bp.route("/api/patients/<int:patient_id>/medical-history", methods=["POST"])
def add_patient_medical_history(patient_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        patient = add_medical_history(
            patient_id, data.get("history")
        )
        return jsonify(patient), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400
