
from flask import (
    Blueprint, request, jsonify, render_template,
    session, redirect, url_for
)

from backend.services.patient.patient_service import (
    get_patient_history,
    add_patient_details,
    add_allergies,
    add_medical_conditions,
    add_medications,
    add_previous_surgeries,
    add_medical_history,
    update_patient_history
)

patient_bp = Blueprint("patient", __name__)


def get_logged_in_patient(patient_id):
    logged_in_id = session.get("patient_id")

    if not logged_in_id:
        return False

    return logged_in_id == patient_id


# Patient History Page
@patient_bp.route("/patient-history")
def patient_history_page():
    patient_id = session.get("patient_id")

    if not patient_id:
        return redirect(url_for("auth.login"))

    patient = get_patient_history(patient_id)

    return render_template(
        "patient_history.html",
        patient=patient
    )


# Get Patient Details
@patient_bp.route("/api/patients/<int:patient_id>", methods=["GET"])
def get_patient(patient_id):
    if not get_logged_in_patient(patient_id):
        return jsonify({"error": "Unauthorized access."}), 401

    try:
        patient = get_patient_history(patient_id)
        return jsonify(patient), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Save Patient Details
@patient_bp.route("/api/patients/<int:patient_id>", methods=["POST"])
def create_patient(patient_id):
    if not get_logged_in_patient(patient_id):
        return jsonify({"error": "Unauthorized access."}), 401

    try:
        data = request.get_json(silent=True)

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
            "message": "Patient details saved successfully.",
            "patient": patient
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Update Patient History
@patient_bp.route("/api/patients/<int:patient_id>/history", methods=["PUT"])
def update_history(patient_id):
    if not get_logged_in_patient(patient_id):
        return jsonify({"error": "Unauthorized access."}), 401

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        result = update_patient_history(patient_id, data)
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Add Allergies
@patient_bp.route("/api/patients/<int:patient_id>/allergies", methods=["POST"])
def add_patient_allergies(patient_id):
    if not get_logged_in_patient(patient_id):
        return jsonify({"error": "Unauthorized access."}), 401

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        patient = add_allergies(patient_id, data.get("allergies"))
        return jsonify(patient), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Add Medical Conditions
@patient_bp.route("/api/patients/<int:patient_id>/conditions", methods=["POST"])
def add_patient_conditions(patient_id):
    if not get_logged_in_patient(patient_id):
        return jsonify({"error": "Unauthorized access."}), 401

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        patient = add_medical_conditions(
            patient_id, data.get("conditions")
        )
        return jsonify(patient), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Add Medications
@patient_bp.route("/api/patients/<int:patient_id>/medications", methods=["POST"])
def add_patient_medications(patient_id):
    if not get_logged_in_patient(patient_id):
        return jsonify({"error": "Unauthorized access."}), 401

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        patient = add_medications(
            patient_id, data.get("medications")
        )

        return jsonify({
            "message": "Medications saved successfully.",
            "patient": patient
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Add Previous Surgeries
@patient_bp.route("/api/patients/<int:patient_id>/surgeries", methods=["POST"])
def add_patient_surgeries(patient_id):
    if not get_logged_in_patient(patient_id):
        return jsonify({"error": "Unauthorized access."}), 401

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        patient = add_previous_surgeries(
            patient_id, data.get("surgeries")
        )
        return jsonify(patient), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Add Medical History
@patient_bp.route("/api/patients/<int:patient_id>/medical-history", methods=["POST"])
def add_patient_medical_history(patient_id):
    if not get_logged_in_patient(patient_id):
        return jsonify({"error": "Unauthorized access."}), 401

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        patient = add_medical_history(
            patient_id, data.get("history")
        )
        return jsonify(patient), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400
