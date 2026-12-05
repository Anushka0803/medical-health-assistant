
from datetime import datetime

from database.db import SessionLocal
from database.models import Patient, Appointment


def validate_patient_id(patient_id):
    if isinstance(patient_id, bool) or not isinstance(patient_id, int) or patient_id <= 0:
        raise ValueError("Patient ID must be a positive integer.")


def validate_appointment_id(appointment_id):
    if isinstance(appointment_id, bool) or not isinstance(appointment_id, int) or appointment_id <= 0:
        raise ValueError("Appointment ID must be a positive integer.")


def validate_appointment_details(doctor_name, appointment_date, appointment_time):
    if not isinstance(doctor_name, str) or not doctor_name.strip():
        raise ValueError("Doctor name cannot be empty.")

    try:
        datetime.strptime(appointment_date, "%Y-%m-%d")
    except (ValueError, TypeError):
        raise ValueError("Appointment date must use YYYY-MM-DD format.")

    try:
        datetime.strptime(appointment_time, "%H:%M")
    except (ValueError, TypeError):
        raise ValueError("Appointment time must use HH:MM format.")

    appointment_datetime = datetime.strptime(
        f"{appointment_date} {appointment_time}",
        "%Y-%m-%d %H:%M"
    )

    if appointment_datetime <= datetime.now():
        raise ValueError("Appointment must be scheduled in the future.")


def appointment_to_dict(appointment):
    return {
        "appointment_id": appointment.appointment_id,
        "patient_id": appointment.patient_id,
        "doctor_name": appointment.doctor_name,
        "appointment_date": appointment.appointment_date,
        "appointment_time": appointment.appointment_time,
        "reason": appointment.reason,
        "status": appointment.status
    }


def book_appointment(
    patient_id,
    doctor_name,
    appointment_date,
    appointment_time,
    reason=None
):
    validate_patient_id(patient_id)

    validate_appointment_details(
        doctor_name,
        appointment_date,
        appointment_time
    )

    if reason is not None and not isinstance(reason, str):
        raise ValueError("Appointment reason must be text.")

    with SessionLocal() as session:
        try:
            patient = session.get(Patient, patient_id)

            if patient is None:
                raise ValueError("Patient not found.")

            appointment = Appointment(
                patient_id=patient_id,
                doctor_name=doctor_name.strip(),
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                reason=reason.strip() if reason else None,
                status="scheduled"
            )

            session.add(appointment)
            session.commit()
            session.refresh(appointment)

            return appointment_to_dict(appointment)

        except Exception:
            session.rollback()
            raise


def get_appointments(patient_id):
    validate_patient_id(patient_id)

    with SessionLocal() as session:
        appointments = session.query(Appointment).filter_by(
            patient_id=patient_id
        ).order_by(
            Appointment.appointment_date,
            Appointment.appointment_time
        ).all()

        return [
            appointment_to_dict(item)
            for item in appointments
        ]


def update_appointment(patient_id, appointment_id, updated_data):
    validate_patient_id(patient_id)
    validate_appointment_id(appointment_id)

    if not isinstance(updated_data, dict) or not updated_data:
        raise ValueError("Please provide appointment details to update.")

    allowed_fields = [
        "doctor_name",
        "appointment_date",
        "appointment_time",
        "reason"
    ]

    for field in updated_data:
        if field not in allowed_fields:
            raise ValueError(f"Invalid appointment field: {field}")

    with SessionLocal() as session:
        try:
            appointment = session.query(Appointment).filter_by(
                patient_id=patient_id,
                appointment_id=appointment_id
            ).first()

            if appointment is None:
                raise ValueError("Appointment not found.")

            doctor_name = updated_data.get(
                "doctor_name", appointment.doctor_name
            )
            appointment_date = updated_data.get(
                "appointment_date", appointment.appointment_date
            )
            appointment_time = updated_data.get(
                "appointment_time", appointment.appointment_time
            )
            reason = updated_data.get("reason", appointment.reason)

            validate_appointment_details(
                doctor_name,
                appointment_date,
                appointment_time
            )

            if reason is not None and not isinstance(reason, str):
                raise ValueError("Appointment reason must be text.")

            appointment.doctor_name = doctor_name.strip()
            appointment.appointment_date = appointment_date
            appointment.appointment_time = appointment_time
            appointment.reason = reason.strip() if reason else None

            session.commit()
            session.refresh(appointment)

            return appointment_to_dict(appointment)

        except Exception:
            session.rollback()
            raise


def cancel_appointment(patient_id, appointment_id):
    validate_patient_id(patient_id)
    validate_appointment_id(appointment_id)

    with SessionLocal() as session:
        try:
            appointment = session.query(Appointment).filter_by(
                patient_id=patient_id,
                appointment_id=appointment_id
            ).first()

            if appointment is None:
                raise ValueError("Appointment not found.")

            appointment.status = "cancelled"

            session.commit()
            session.refresh(appointment)

            return appointment_to_dict(appointment)

        except Exception:
            session.rollback()
            raise
