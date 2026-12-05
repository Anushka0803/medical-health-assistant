
from backend.services.patient.patient_service import get_patient_history
from backend.services.medicine.medicine_service import get_medicines
from backend.services.medicine.reminder_service import get_reminders
from backend.services.appointments.appointment_service import get_appointments


def get_patient_info(patient_id: int):
    """Get patient medical history."""
    return get_patient_history(patient_id)


def get_patient_medicines(patient_id: int):
    """Get patient's medicines."""
    return get_medicines(patient_id)


def get_patient_reminders(patient_id: int):
    """Get patient's medicine reminders."""
    return get_reminders(patient_id)


def get_patient_appointments(patient_id: int):
    """Get patient's appointments."""
    return get_appointments(patient_id)
