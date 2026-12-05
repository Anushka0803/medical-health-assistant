
from flask import Blueprint, request, jsonify

from backend.services.medicine.medicine_service import (
    add_medicine,
    get_medicines,
    update_medicine,
    delete_medicine
)

medicine_bp = Blueprint("medicine", __name__)


# Add a medicine
@medicine_bp.route("/api/patients/<int:patient_id>/medicines", methods=["POST"])
def create_medicine(patient_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        medicine = add_medicine(
            patient_id=patient_id,
            name=data.get("name"),
            dosage=data.get("dosage"),
            frequency=data.get("frequency"),
            start_date=data.get("start_date"),
            end_date=data.get("end_date")
        )

        return jsonify({
            "message": "Medicine added successfully.",
            "medicine": medicine
        }), 201

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Get all medicines of a patient
@medicine_bp.route("/api/patients/<int:patient_id>/medicines", methods=["GET"])
def list_medicines(patient_id):
    try:
        medicines = get_medicines(patient_id)

        return jsonify({
            "patient_id": patient_id,
            "medicines": medicines
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Update a medicine
@medicine_bp.route(
    "/api/patients/<int:patient_id>/medicines/<int:medicine_id>",
    methods=["PUT"]
)
def edit_medicine(patient_id, medicine_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        medicine = update_medicine(
            patient_id,
            medicine_id,
            data
        )

        return jsonify({
            "message": "Medicine updated successfully.",
            "medicine": medicine
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Delete a medicine
@medicine_bp.route(
    "/api/patients/<int:patient_id>/medicines/<int:medicine_id>",
    methods=["DELETE"]
)
def remove_medicine(patient_id, medicine_id):
    try:
        result = delete_medicine(patient_id, medicine_id)
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400
