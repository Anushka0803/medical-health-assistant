
from flask import (
    Blueprint, request, jsonify,
    render_template, session, redirect, url_for
)

from backend.services.medicine.reminder_service import (
    schedule_reminder,
    save_reminder_job_id,
    get_reminders,
    update_reminder_status,
    delete_reminder
)

from backend.services.medicine.scheduler import (
    schedule_notification,
    cancel_notification
)

from backend.services.patient.patient_service import get_patient_history

reminder_bp = Blueprint("reminder", __name__)


# Open Medicine Reminder page
@reminder_bp.route("/medicine-reminder")
def medicine_reminder_page():

    if not session.get("patient_id"):
        return redirect(url_for("auth.login"))

    patient_id = session["patient_id"]

    # Automatically create patient record if it does not exist
    get_patient_history(patient_id)

    return render_template(
        "medicine_reminder.html",
        patient_id=patient_id
    )


# Create a medicine reminder
@reminder_bp.route(
    "/api/patients/<int:patient_id>/reminders",
    methods=["POST"]
)
def create_reminder(patient_id):

    reminder = None
    notification = None

    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        reminder = schedule_reminder(
            patient_id=patient_id,
            medicine_id=data.get("medicine_id"),
            medicine_name=data.get("medicine_name"),
            reminder_date=data.get("reminder_date"),
            reminder_time=data.get("reminder_time")
        )

        notification = schedule_notification(
            patient_id=patient_id,
            medicine_name=reminder["medicine_name"],
            reminder_date=reminder["reminder_date"],
            reminder_time=reminder["reminder_time"]
        )

        reminder = save_reminder_job_id(
            patient_id,
            reminder["reminder_id"],
            notification["job_id"]
        )

        return jsonify({
            "message": "Reminder scheduled successfully.",
            "reminder": reminder,
            "notification": notification
        }), 201

    except ValueError as error:

        if notification:
            cancel_notification(notification["job_id"])

        if reminder:
            delete_reminder(patient_id, reminder["reminder_id"])

        return jsonify({"error": str(error)}), 400


# Get all reminders
@reminder_bp.route(
    "/api/patients/<int:patient_id>/reminders",
    methods=["GET"]
)
def list_reminders(patient_id):

    try:
        reminders = get_reminders(patient_id)

        return jsonify({
            "patient_id": patient_id,
            "reminders": reminders
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Update reminder status
@reminder_bp.route(
    "/api/patients/<int:patient_id>/reminders/<int:reminder_id>",
    methods=["PUT"]
)
def edit_reminder_status(patient_id, reminder_id):

    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        reminder = update_reminder_status(
            patient_id,
            reminder_id,
            data.get("status")
        )

        if reminder["status"] in ["taken", "missed"]:
            job_id = reminder.get("job_id")

            if job_id:
                cancel_notification(job_id)

        return jsonify({
            "message": "Reminder status updated successfully.",
            "reminder": reminder
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Delete a reminder
@reminder_bp.route(
    "/api/patients/<int:patient_id>/reminders/<int:reminder_id>",
    methods=["DELETE"]
)
def remove_reminder(patient_id, reminder_id):

    try:
        reminder = delete_reminder(patient_id, reminder_id)

        job_id = reminder.get("job_id")

        if job_id:
            cancel_notification(job_id)

        return jsonify({
            "message": "Reminder deleted and notification cancelled successfully."
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400
