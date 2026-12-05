
from datetime import datetime

from database.db import SessionLocal
from database.models import Patient, Medicine


def validate_patient_id(patient_id):
    if isinstance(patient_id, bool) or not isinstance(patient_id, int) or patient_id <= 0:
        raise ValueError("Patient ID must be a positive integer.")


def validate_medicine_details(name, dosage, frequency):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Medicine name cannot be empty.")

    if not isinstance(dosage, str) or not dosage.strip():
        raise ValueError("Medicine dosage cannot be empty.")

    if not isinstance(frequency, str) or not frequency.strip():
        raise ValueError("Medicine frequency cannot be empty.")


def validate_date(date_value, field_name):
    if date_value is not None:
        try:
            datetime.strptime(date_value, "%Y-%m-%d")
        except (ValueError, TypeError):
            raise ValueError(f"{field_name} must use YYYY-MM-DD format.")


def medicine_to_dict(medicine):
    return {
        "medicine_id": medicine.medicine_id,
        "patient_id": medicine.patient_id,
        "name": medicine.name,
        "dosage": medicine.dosage,
        "frequency": medicine.frequency,
        "start_date": medicine.start_date,
        "end_date": medicine.end_date
    }


def add_medicine(patient_id, name, dosage, frequency, start_date=None, end_date=None):
    validate_patient_id(patient_id)
    validate_medicine_details(name, dosage, frequency)

    validate_date(start_date, "Start date")
    validate_date(end_date, "End date")

    if start_date and end_date and end_date < start_date:
        raise ValueError("End date cannot be before start date.")

    with SessionLocal() as session:
        try:
            patient = session.get(Patient, patient_id)

            if patient is None:
                raise ValueError("Patient not found.")

            medicine = Medicine(
                patient_id=patient_id,
                name=name.strip(),
                dosage=dosage.strip(),
                frequency=frequency.strip(),
                start_date=start_date,
                end_date=end_date
            )

            session.add(medicine)
            session.commit()
            session.refresh(medicine)

            return medicine_to_dict(medicine)

        except Exception:
            session.rollback()
            raise


def get_medicines(patient_id):
    validate_patient_id(patient_id)

    with SessionLocal() as session:
        medicines = session.query(Medicine).filter_by(
            patient_id=patient_id
        ).order_by(Medicine.medicine_id).all()

        return [medicine_to_dict(medicine) for medicine in medicines]


def update_medicine(patient_id, medicine_id, updated_data):
    validate_patient_id(patient_id)

    if isinstance(medicine_id, bool) or not isinstance(medicine_id, int) or medicine_id <= 0:
        raise ValueError("Medicine ID must be a positive integer.")

    if not isinstance(updated_data, dict) or not updated_data:
        raise ValueError("Please provide medicine details to update.")

    allowed_fields = [
        "name",
        "dosage",
        "frequency",
        "start_date",
        "end_date"
    ]

    for field in updated_data:
        if field not in allowed_fields:
            raise ValueError(f"Invalid medicine field: {field}")

    with SessionLocal() as session:
        try:
            medicine = session.query(Medicine).filter_by(
                patient_id=patient_id,
                medicine_id=medicine_id
            ).first()

            if medicine is None:
                raise ValueError("Medicine not found.")

            new_name = updated_data.get("name", medicine.name)
            new_dosage = updated_data.get("dosage", medicine.dosage)
            new_frequency = updated_data.get("frequency", medicine.frequency)
            new_start_date = updated_data.get("start_date", medicine.start_date)
            new_end_date = updated_data.get("end_date", medicine.end_date)

            validate_medicine_details(
                new_name, new_dosage, new_frequency
            )

            validate_date(new_start_date, "Start date")
            validate_date(new_end_date, "End date")

            if new_start_date and new_end_date and new_end_date < new_start_date:
                raise ValueError("End date cannot be before start date.")

            medicine.name = new_name.strip()
            medicine.dosage = new_dosage.strip()
            medicine.frequency = new_frequency.strip()
            medicine.start_date = new_start_date
            medicine.end_date = new_end_date

            session.commit()
            session.refresh(medicine)

            return medicine_to_dict(medicine)

        except Exception:
            session.rollback()
            raise


def delete_medicine(patient_id, medicine_id):
    validate_patient_id(patient_id)

    if isinstance(medicine_id, bool) or not isinstance(medicine_id, int) or medicine_id <= 0:
        raise ValueError("Medicine ID must be a positive integer.")

    with SessionLocal() as session:
        try:
            medicine = session.query(Medicine).filter_by(
                patient_id=patient_id,
                medicine_id=medicine_id
            ).first()

            if medicine is None:
                raise ValueError("Medicine not found.")

            session.delete(medicine)
            session.commit()

            return {"message": "Medicine deleted successfully."}

        except Exception:
            session.rollback()
            raise
