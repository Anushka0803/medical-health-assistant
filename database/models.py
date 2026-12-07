
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    JSON,
    UniqueConstraint
)
from sqlalchemy.orm import relationship

from database.db import Base


class Patient(Base):
    __tablename__ = "patients"

    patient_id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=True)
    age = Column(Integer, nullable=True)
    blood_group = Column(String(5), nullable=True)
    contact = Column(String(10), nullable=True)

    history_entries = relationship(
        "PatientHistory",
        back_populates="patient",
        cascade="all, delete-orphan"
    )

    medicines = relationship(
        "Medicine",
        back_populates="patient",
        cascade="all, delete-orphan"
    )

    reminders = relationship(
        "Reminder",
        back_populates="patient",
        cascade="all, delete-orphan"
    )

    appointments = relationship(
        "Appointment",
        back_populates="patient",
        cascade="all, delete-orphan"
    )


class PatientHistory(Base):
    __tablename__ = "patient_history"

    id = Column(Integer, primary_key=True, autoincrement=True)

    patient_id = Column(
        Integer,
        ForeignKey("patients.patient_id"),
        nullable=False
    )

    field = Column(String(50), nullable=False)
    value = Column(JSON, nullable=False)

    __table_args__ = (
        UniqueConstraint("patient_id", "field"),
    )

    patient = relationship(
        "Patient",
        back_populates="history_entries"
    )


class Medicine(Base):
    __tablename__ = "medicines"

    medicine_id = Column(Integer, primary_key=True, autoincrement=True)

    patient_id = Column(
        Integer,
        ForeignKey("patients.patient_id"),
        nullable=False
    )

    name = Column(String(150), nullable=False)
    dosage = Column(String(100), nullable=False)
    frequency = Column(String(100), nullable=False)
    start_date = Column(String(10), nullable=True)
    end_date = Column(String(10), nullable=True)

    patient = relationship("Patient", back_populates="medicines")

    reminders = relationship(
        "Reminder",
        back_populates="medicine",
        cascade="all, delete-orphan"
    )


class Reminder(Base):
    __tablename__ = "reminders"

    reminder_id = Column(Integer, primary_key=True, autoincrement=True)

    patient_id = Column(
        Integer,
        ForeignKey("patients.patient_id"),
        nullable=False
    )

    medicine_id = Column(
        Integer,
        ForeignKey("medicines.medicine_id"),
        nullable=False
    )

    medicine_name = Column(String(150), nullable=False)
    reminder_date = Column(String(10), nullable=False)
    reminder_time = Column(String(5), nullable=False)
    status = Column(String(20), default="pending")
    job_id = Column(String(100), nullable=True)

    patient = relationship("Patient", back_populates="reminders")

    medicine = relationship(
        "Medicine",
        back_populates="reminders"
    )


class Appointment(Base):
    __tablename__ = "appointments"

    appointment_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    patient_id = Column(
        Integer,
        ForeignKey("patients.patient_id"),
        nullable=False
    )

    doctor_name = Column(String(100), nullable=False)
    appointment_date = Column(String(10), nullable=False)
    appointment_time = Column(String(5), nullable=False)
    reason = Column(String(255), nullable=True)
    status = Column(String(20), default="scheduled")

    patient = relationship(
        "Patient",
        back_populates="appointments"
    )

class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
