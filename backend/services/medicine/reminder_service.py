
from datetime import datetime

from database.db import SessionLocal
from database.models import Patient, Medicine, Reminder


def validate_patient_id(patient_id):
    if isinstance(patient_id, bool) or not isinstance(patient_id, int) or patient_id <= 0:
        raise ValueError("Patient ID must be a positive integer.")


def validate_reminder_id(reminder_id):
    if isinstance(reminder_id, bool) or not isinstance(reminder_id, int) or reminder_id <= 0:
        raise ValueError("Reminder ID must be a positive integer.")


def reminder_to_dict(reminder):
    return {
        "reminder_id": reminder.reminder_id,
        "patient_id": reminder.patient_id,
        "medicine_id": reminder.medicine_id,
        "medicine_name": reminder.medicine_name,
        "reminder_date": reminder.reminder_date,
        "reminder_time": reminder.reminder_time,
        "status": reminder.status,
        "job_id": reminder.job_id
    }


def schedule_reminder(patient_id, medicine_id, medicine_name, reminder_date, reminder_time):
    validate_patient_id(patient_id)

    if isinstance(medicine_id, bool) or not isinstance(medicine_id, int) or medicine_id <= 0:
        raise ValueError("Medicine ID must be a positive integer.")

    if not isinstance(medicine_name, str) or not medicine_name.strip():
        raise ValueError("Medicine name cannot be empty.")

    try:
        datetime.strptime(reminder_date, "%Y-%m-%d")
    except (ValueError, TypeError):
        raise ValueError("Date must use YYYY-MM-DD format.")

    try:
        datetime.strptime(reminder_time, "%H:%M")
    except (ValueError, TypeError):
        raise ValueError("Time must use HH:MM format.")

    with SessionLocal() as session:
        try:
            patient = session.get(Patient, patient_id)

            if patient is None:
                raise ValueError("Patient not found.")

            medicine = session.query(Medicine).filter_by(
                medicine_id=medicine_id,
                patient_id=patient_id
            ).first()

            if medicine is None:
                raise ValueError("Medicine not found for this patient.")

            reminder = Reminder(
                patient_id=patient_id,
                medicine_id=medicine_id,
                medicine_name=medicine_name.strip(),
                reminder_date=reminder_date,
                reminder_time=reminder_time,
                status="pending",
                job_id=None
            )

            session.add(reminder)
            session.commit()
            session.refresh(reminder)

            return reminder_to_dict(reminder)

        except Exception:
            session.rollback()
            raise


def save_reminder_job_id(patient_id, reminder_id, job_id):
    validate_patient_id(patient_id)
    validate_reminder_id(reminder_id)

    with SessionLocal() as session:
        try:
            reminder = session.query(Reminder).filter_by(
                patient_id=patient_id,
                reminder_id=reminder_id
            ).first()

            if reminder is None:
                raise ValueError("Reminder not found.")

            reminder.job_id = job_id

            session.commit()
            session.refresh(reminder)

            return reminder_to_dict(reminder)

        except Exception:
            session.rollback()
            raise


def get_reminders(patient_id):
    validate_patient_id(patient_id)

    with SessionLocal() as session:
        patient = session.get(Patient, patient_id)

        if patient is None:
            raise ValueError("Patient not found.")

        reminders = session.query(Reminder).filter_by(
            patient_id=patient_id
        ).order_by(Reminder.reminder_id).all()

        return [reminder_to_dict(item) for item in reminders]


def update_reminder_status(patient_id, reminder_id, status):
    validate_patient_id(patient_id)
    validate_reminder_id(reminder_id)

    if status not in ["taken", "missed"]:
        raise ValueError("Status must be 'taken' or 'missed'.")

    with SessionLocal() as session:
        try:
            patient = session.get(Patient, patient_id)

            if patient is None:
                raise ValueError("Patient not found.")

            reminder = session.query(Reminder).filter_by(
                patient_id=patient_id,
                reminder_id=reminder_id
            ).first()

            if reminder is None:
                raise ValueError("Reminder not found.")

            reminder.status = status

            session.commit()
            session.refresh(reminder)

            return reminder_to_dict(reminder)

        except Exception:
            session.rollback()
            raise


def delete_reminder(patient_id, reminder_id):
    validate_patient_id(patient_id)
    validate_reminder_id(reminder_id)

    with SessionLocal() as session:
        try:
            patient = session.get(Patient, patient_id)

            if patient is None:
                raise ValueError("Patient not found.")

            reminder = session.query(Reminder).filter_by(
                patient_id=patient_id,
                reminder_id=reminder_id
            ).first()

            if reminder is None:
                raise ValueError("Reminder not found.")

            result = reminder_to_dict(reminder)

            session.delete(reminder)
            session.commit()

            return result

        except Exception:
            session.rollback()
            raise
