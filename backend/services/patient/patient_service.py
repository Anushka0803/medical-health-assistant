
from datetime import datetime

from database.db import SessionLocal
from database.models import Patient, PatientHistory


VALID_BLOOD_GROUPS = [
    "A+", "A-", "B+", "B-",
    "AB+", "AB-", "O+", "O-"
]

HISTORY_FIELDS = [
    "allergies",
    "medical_conditions",
    "medications",
    "previous_appointments",
    "previous_surgeries",
    "medical_history"
]


def validate_patient_id(patient_id):
    if isinstance(patient_id, bool) or not isinstance(patient_id, int) or patient_id <= 0:
        raise ValueError("Patient ID must be a positive integer.")


def validate_patient_details(name, age, blood_group, contact):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Patient name cannot be empty.")

    if isinstance(age, bool) or not isinstance(age, int) or not 0 <= age <= 120:
        raise ValueError("Age must be between 0 and 120.")

    if not isinstance(blood_group, str) or blood_group.upper() not in VALID_BLOOD_GROUPS:
        raise ValueError("Invalid blood group.")

    if not isinstance(contact, str) or not contact.isdigit() or len(contact) != 10:
        raise ValueError("Contact must contain exactly 10 digits.")


def create_patient_record(patient_id, session):
    validate_patient_id(patient_id)

    patient = session.get(Patient, patient_id)

    if patient is None:
        patient = Patient(patient_id=patient_id)
        session.add(patient)
        session.flush()

        for field in HISTORY_FIELDS:
            session.add(
                PatientHistory(
                    patient_id=patient_id,
                    field=field,
                    value=[]
                )
            )

    return patient


def get_history_data(patient_id, session):
    patient = session.get(Patient, patient_id)

    if patient is None:
        return {}

    return {
        entry.field: entry.value
        for entry in patient.history_entries
    }


def patient_to_dict(patient, session):
    history = get_history_data(patient.patient_id, session)

    return {
        "patient_id": patient.patient_id,
        "name": patient.name,
        "age": patient.age,
        "blood_group": patient.blood_group,
        "contact": patient.contact,
        "allergies": history.get("allergies", []),
        "medical_conditions": history.get("medical_conditions", []),
        "medications": history.get("medications", []),
        "previous_appointments": history.get("previous_appointments", []),
        "previous_surgeries": history.get("previous_surgeries", []),
        "medical_history": history.get("medical_history", [])
    }


def add_patient_details(patient_id, name, age, blood_group, contact):
    validate_patient_id(patient_id)
    validate_patient_details(name, age, blood_group, contact)

    with SessionLocal() as session:
        try:
            patient = create_patient_record(patient_id, session)

            patient.name = name.strip()
            patient.age = age
            patient.blood_group = blood_group.upper()
            patient.contact = contact

            session.commit()

            return patient_to_dict(patient, session)

        except Exception:
            session.rollback()
            raise


def update_history_field(patient_id, field, value):
    with SessionLocal() as session:
        try:
            create_patient_record(patient_id, session)

            entry = session.query(PatientHistory).filter_by(
                patient_id=patient_id,
                field=field
            ).first()

            if entry is None:
                entry = PatientHistory(
                    patient_id=patient_id,
                    field=field,
                    value=value
                )
                session.add(entry)
            else:
                entry.value = value

            session.commit()

            patient = session.get(Patient, patient_id)
            return patient_to_dict(patient, session)

        except Exception:
            session.rollback()
            raise


def add_allergies(patient_id, allergies):
    validate_patient_id(patient_id)

    if not isinstance(allergies, list) or not allergies:
        raise ValueError("Please provide at least one allergy.")

    if any(not isinstance(item, str) or not item.strip() for item in allergies):
        raise ValueError("Allergy names cannot be empty.")

    with SessionLocal() as session:
        try:
            create_patient_record(patient_id, session)

            entry = session.query(PatientHistory).filter_by(
                patient_id=patient_id,
                field="allergies"
            ).first()

            entry.value = entry.value + [
                item.strip() for item in allergies
            ]

            session.commit()

            return patient_to_dict(
                session.get(Patient, patient_id), session
            )

        except Exception:
            session.rollback()
            raise


def add_medical_conditions(patient_id, conditions):
    validate_patient_id(patient_id)

    if not isinstance(conditions, list) or not conditions:
        raise ValueError("Please provide at least one medical condition.")

    if any(not isinstance(item, str) or not item.strip() for item in conditions):
        raise ValueError("Medical condition names cannot be empty.")

    with SessionLocal() as session:
        try:
            create_patient_record(patient_id, session)

            entry = session.query(PatientHistory).filter_by(
                patient_id=patient_id,
                field="medical_conditions"
            ).first()

            entry.value = entry.value + [
                item.strip() for item in conditions
            ]

            session.commit()

            return patient_to_dict(
                session.get(Patient, patient_id), session
            )

        except Exception:
            session.rollback()
            raise


def add_medications(patient_id, medications):
    validate_patient_id(patient_id)

    if not isinstance(medications, list) or not medications:
        raise ValueError("Please provide at least one medication.")

    for medicine in medications:
        if not isinstance(medicine, dict):
            raise ValueError("Each medication must be a dictionary.")

        for field in ["name", "dosage", "frequency"]:
            value = medicine.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Medication {field} cannot be empty.")

    with SessionLocal() as session:
        try:
            create_patient_record(patient_id, session)

            entry = session.query(PatientHistory).filter_by(
                patient_id=patient_id,
                field="medications"
            ).first()

            entry.value = entry.value + [
                {
                    "name": medicine["name"].strip(),
                    "dosage": medicine["dosage"].strip(),
                    "frequency": medicine["frequency"].strip()
                }
                for medicine in medications
            ]

            session.commit()

            return patient_to_dict(
                session.get(Patient, patient_id), session
            )

        except Exception:
            session.rollback()
            raise


def add_previous_surgeries(patient_id, surgeries):
    validate_patient_id(patient_id)

    if not isinstance(surgeries, list) or not surgeries:
        raise ValueError("Please provide surgery details.")

    for surgery in surgeries:
        if not isinstance(surgery, dict):
            raise ValueError("Each surgery must be a dictionary.")

        name = surgery.get("name")
        date = surgery.get("date")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Surgery name cannot be empty.")

        try:
            datetime.strptime(date, "%Y-%m-%d")
        except (ValueError, TypeError):
            raise ValueError("Surgery date must use YYYY-MM-DD format.")

    with SessionLocal() as session:
        try:
            create_patient_record(patient_id, session)

            entry = session.query(PatientHistory).filter_by(
                patient_id=patient_id,
                field="previous_surgeries"
            ).first()

            entry.value = entry.value + surgeries

            session.commit()

            return patient_to_dict(
                session.get(Patient, patient_id), session
            )

        except Exception:
            session.rollback()
            raise


def add_medical_history(patient_id, history):
    validate_patient_id(patient_id)

    if not isinstance(history, list) or not history:
        raise ValueError("Please provide medical history.")

    if any(not isinstance(item, str) or not item.strip() for item in history):
        raise ValueError("Medical history entries cannot be empty.")

    with SessionLocal() as session:
        try:
            create_patient_record(patient_id, session)

            entry = session.query(PatientHistory).filter_by(
                patient_id=patient_id,
                field="medical_history"
            ).first()

            entry.value = entry.value + [
                item.strip() for item in history
            ]

            session.commit()

            return patient_to_dict(
                session.get(Patient, patient_id), session
            )

        except Exception:
            session.rollback()
            raise


def update_patient_history(patient_id, history_data):
    validate_patient_id(patient_id)

    if not isinstance(history_data, dict):
        raise ValueError("History data must be a dictionary.")

    if not history_data:
        raise ValueError("Please provide history data to update.")

    for key, value in history_data.items():
        if key not in HISTORY_FIELDS:
            raise ValueError(f"Invalid history field: {key}")

        if not isinstance(value, list):
            raise ValueError(f"{key} must be a list.")

    with SessionLocal() as session:
        try:
            create_patient_record(patient_id, session)

            for key, value in history_data.items():
                entry = session.query(PatientHistory).filter_by(
                    patient_id=patient_id,
                    field=key
                ).first()

                if entry is None:
                    session.add(
                        PatientHistory(
                            patient_id=patient_id,
                            field=key,
                            value=value
                        )
                    )
                else:
                    entry.value = value

            session.commit()

            return {
                "patient_id": patient_id,
                "updated_data": history_data,
                "message": "Patient history updated successfully"
            }

        except Exception:
            session.rollback()
            raise


def get_patient_history(patient_id):
    validate_patient_id(patient_id)

    with SessionLocal() as session:
        patient = create_patient_record(patient_id, session)
        session.commit()

        return patient_to_dict(patient, session)
