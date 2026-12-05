
import pytest

from database.db import Base, engine, SessionLocal
from database.models import Patient, Medicine
from backend.services.medicine.medicine_service import add_medicine
from backend.services.medicine.reminder_service import (
    schedule_reminder,
    get_reminders,
    update_reminder_status,
    delete_reminder
)


@pytest.fixture
def patient_and_medicines():
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as session:
        existing = session.get(Patient, 101)

        if existing is None:
            existing = Patient(patient_id=101, name="Test Patient")
            session.add(existing)
            session.commit()

    medicine1 = add_medicine(
        101, "Vitamin D", "1000 IU", "Once daily"
    )
    medicine2 = add_medicine(
        101, "Paracetamol", "500 mg", "Twice daily"
    )

    yield 101, medicine1["medicine_id"], medicine2["medicine_id"]

    with SessionLocal() as session:
        session.query(Patient).filter_by(patient_id=101).delete()
        session.commit()


def test_schedule_reminder(patient_and_medicines):
    patient_id, medicine1, medicine2 = patient_and_medicines

    reminder = schedule_reminder(
        patient_id, medicine1, "Vitamin D",
        "2026-12-04", "09:00"
    )
    assert reminder is not None


def test_get_reminders(patient_and_medicines):
    patient_id, medicine1, _ = patient_and_medicines

    schedule_reminder(
        patient_id, medicine1, "Vitamin D",
        "2026-12-04", "09:00"
    )
    assert len(get_reminders(patient_id)) >= 1


def test_update_reminder(patient_and_medicines):
    patient_id, medicine1, _ = patient_and_medicines

    reminder = schedule_reminder(
        patient_id, medicine1, "Vitamin D",
        "2026-12-04", "09:00"
    )

    updated = update_reminder_status(
        patient_id, reminder["reminder_id"], "taken"
    )
    assert updated is not None


def test_delete_reminder(patient_and_medicines):
    patient_id, medicine1, _ = patient_and_medicines

    reminder = schedule_reminder(
        patient_id, medicine1, "Vitamin D",
        "2026-12-04", "09:00"
    )

    result = delete_reminder(
        patient_id, reminder["reminder_id"]
    )
    assert result


def test_invalid_reminder_status(patient_and_medicines):
    patient_id, medicine1, _ = patient_and_medicines

    reminder = schedule_reminder(
        patient_id, medicine1, "Vitamin D",
        "2026-12-04", "09:00"
    )

    with pytest.raises(ValueError):
        update_reminder_status(
            patient_id, reminder["reminder_id"], "completed"
        )
