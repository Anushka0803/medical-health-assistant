
from flask import (
    Blueprint,
    request,
    jsonify,
    session,
    render_template,
    redirect,
    url_for
)

from modules.agentic_assistant.agent import chat_with_agent

from backend.services.appointments.appointment_service import (
    book_appointment,
    cancel_appointment
)

from backend.services.medicine.reminder_service import (
    schedule_reminder,
    save_reminder_job_id,
    delete_reminder
)

from backend.services.medicine.scheduler import (
    schedule_notification,
    cancel_notification
)


agent_bp = Blueprint("agent", __name__)


def get_logged_in_patient():
    return session.get("patient_id")


# Agentic AI Page
@agent_bp.route("/agentic-ai")
def agent_page():

    if not get_logged_in_patient():
        return redirect(url_for("auth.login"))

    return render_template("agentic_ai.html")


# AI Chat API
@agent_bp.route("/api/agent/chat", methods=["POST"])
def agent_chat():

    patient_id = get_logged_in_patient()

    if not patient_id:
        return jsonify({"error": "Please login first."}), 401

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        message = data.get("message")

        if not isinstance(message, str) or not message.strip():
            return jsonify({"error": "Message cannot be empty."}), 400

        if len(message) > 2000:
            return jsonify({"error": "Message is too long."}), 400

        result = chat_with_agent(message, patient_id)

        if not result["success"]:
            return jsonify({"error": result["error"]}), 503

        return jsonify({
            "message": message,
            "response": result["response"]
        }), 200

    except Exception as error:
        print("Agent Route Error:", error)
        return jsonify({
            "error": "Something went wrong while processing your request."
        }), 500


# Appointment Booking with Confirmation
@agent_bp.route("/api/agent/book-appointment", methods=["POST"])
def agent_book_appointment():

    patient_id = get_logged_in_patient()

    if not patient_id:
        return jsonify({"error": "Please login first."}), 401

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        if data.get("confirmed") is not True:
            return jsonify({
                "error": "User confirmation is required before booking."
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

    except Exception as error:
        print("Appointment Booking Error:", error)
        return jsonify({
            "error": "Something went wrong while booking the appointment."
        }), 500


# Medicine Reminder Creation with Confirmation
@agent_bp.route("/api/agent/create-reminder", methods=["POST"])
def agent_create_reminder():

    patient_id = get_logged_in_patient()

    if not patient_id:
        return jsonify({"error": "Please login first."}), 401

    reminder = None
    notification = None

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        if data.get("confirmed") is not True:
            return jsonify({
                "error": "User confirmation is required before creating a reminder."
            }), 400

        reminder = schedule_reminder(
            patient_id=patient_id,
            medicine_id=data.get("medicine_id"),
            medicine_name=data.get("medicine_name"),
            reminder_date=data.get("reminder_date"),
            reminder_time=data.get("reminder_time")
        )

        notification = schedule_notification(
            patient_id=reminder["patient_id"],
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
            "message": "Medicine reminder created successfully.",
            "reminder": reminder,
            "notification": notification
        }), 201

    except ValueError as error:

        if notification:
            cancel_notification(notification["job_id"])

        if reminder:
            delete_reminder(patient_id, reminder["reminder_id"])

        return jsonify({"error": str(error)}), 400

    except Exception as error:
        print("Reminder Creation Error:", error)

        if notification:
            cancel_notification(notification["job_id"])

        if reminder:
            delete_reminder(patient_id, reminder["reminder_id"])

        return jsonify({
            "error": "Something went wrong while creating the reminder."
        }), 500


# Appointment Cancellation with Confirmation
@agent_bp.route("/api/agent/cancel-appointment", methods=["POST"])
def agent_cancel_appointment():

    patient_id = get_logged_in_patient()

    if not patient_id:
        return jsonify({"error": "Please login first."}), 401

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        if data.get("confirmed") is not True:
            return jsonify({
                "error": "User confirmation is required before cancellation."
            }), 400

        appointment = cancel_appointment(
            patient_id=patient_id,
            appointment_id=data.get("appointment_id")
        )

        return jsonify({
            "message": "Appointment cancelled successfully.",
            "appointment": appointment
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception as error:
        print("Appointment Cancellation Error:", error)
        return jsonify({
            "error": "Something went wrong while cancelling the appointment."
        }), 500


# Medicine Reminder Cancellation with Confirmation
@agent_bp.route("/api/agent/cancel-reminder", methods=["POST"])
def agent_cancel_reminder():

    patient_id = get_logged_in_patient()

    if not patient_id:
        return jsonify({"error": "Please login first."}), 401

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        if data.get("confirmed") is not True:
            return jsonify({
                "error": "User confirmation is required before cancelling the reminder."
            }), 400

        reminder = delete_reminder(
            patient_id=patient_id,
            reminder_id=data.get("reminder_id")
        )

        job_id = reminder.get("job_id")

        if job_id:
            cancel_notification(job_id)

        return jsonify({
            "message": "Reminder cancelled and notification removed successfully.",
            "reminder": reminder
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception as error:
        print("Reminder Cancellation Error:", error)
        return jsonify({
            "error": "Something went wrong while cancelling the reminder."
        }), 500
