
import pytest

from database.db import Base, engine, SessionLocal
from database.models import Patient
from backend.services.medicine.medicine_service import (
    add_medicine,
    get_medicines,
    update_medicine,
    delete_medicine
)


@pytest.fixture
def patient():
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as session:
        existing = session.get(Patient, 101)

        if existing is None:
            existing = Patient(patient_id=101, name="Test Patient")
            session.add(existing)
            session.commit()

    yield 101

    with SessionLocal() as session:
        session.query(Patient).filter_by(patient_id=101).delete()
        session.commit()


def test_add_medicine(patient):
    medicine = add_medicine(
        patient, "Vitamin D", "1000 IU", "Once daily",
        "2026-12-03", "2027-01-03"
    )
    assert medicine["name"] == "Vitamin D"


def test_get_medicines(patient):
    add_medicine(patient, "Vitamin D", "1000 IU", "Once daily")
    medicines = get_medicines(patient)
    assert len(medicines) >= 1


def test_update_medicine(patient):
    medicine = add_medicine(patient, "Vitamin D", "1000 IU", "Once daily")
    updated = update_medicine(
        patient, medicine["medicine_id"], {"dosage": "2000 IU"}
    )
    assert updated["dosage"] == "2000 IU"


def test_delete_medicine(patient):
    medicine = add_medicine(patient, "Vitamin D", "1000 IU", "Once daily")
    result = delete_medicine(patient, medicine["medicine_id"])
    assert result


def test_invalid_medicine(patient):
    with pytest.raises(ValueError):
        add_medicine(patient, "", "500 mg", "Once daily")
