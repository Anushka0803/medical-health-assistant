
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler

from database.db import SessionLocal
from database.models import Reminder


scheduler = BackgroundScheduler()


def send_reminder(medicine_name, patient_id):
    print("\n==============================")
    print("       MEDICINE REMINDER")
    print("==============================")
    print(f"Patient ID: {patient_id}")
    print(f"Medicine: {medicine_name}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Please check your prescribed medicine schedule.")
    print("==============================\n")


def schedule_notification(patient_id, medicine_name, reminder_date, reminder_time):
    try:
        reminder_datetime = datetime.strptime(
            f"{reminder_date} {reminder_time}",
            "%Y-%m-%d %H:%M"
        )
    except (ValueError, TypeError):
        raise ValueError("Invalid reminder date or time.")

    if reminder_datetime <= datetime.now():
        raise ValueError("Reminder date and time must be in the future.")

    job = scheduler.add_job(
        send_reminder,
        trigger="date",
        run_date=reminder_datetime,
        args=[medicine_name, patient_id]
    )

    return {
        "job_id": job.id,
        "patient_id": patient_id,
        "medicine_name": medicine_name,
        "scheduled_time": reminder_datetime.strftime("%Y-%m-%d %H:%M")
    }


def cancel_notification(job_id):
    job = scheduler.get_job(job_id)

    if job:
        scheduler.remove_job(job_id)
        return True

    return False


def restore_pending_reminders():
    with SessionLocal() as session:
        reminders = session.query(Reminder).filter_by(
            status="pending"
        ).all()

        for reminder in reminders:
            if reminder.job_id and scheduler.get_job(reminder.job_id):
                continue

            try:
                notification = schedule_notification(
                    patient_id=reminder.patient_id,
                    medicine_name=reminder.medicine_name,
                    reminder_date=reminder.reminder_date,
                    reminder_time=reminder.reminder_time
                )

                reminder.job_id = notification["job_id"]

                print(
                    f"Restored reminder: {reminder.medicine_name}"
                )

            except ValueError:
                reminder.status = "missed"
                reminder.job_id = None

        session.commit()


def start_scheduler():
    if not scheduler.running:
        restore_pending_reminders()
        scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
