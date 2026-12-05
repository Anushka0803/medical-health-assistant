
from backend.services.medicine.reminder_service import (
    schedule_reminder,
    get_reminders,
    update_reminder_status,
    delete_reminder
)

# Test 1: Schedule a reminder
print("\nTEST 1: SCHEDULE REMINDER")

reminder = schedule_reminder(
    patient_id=101,
    medicine_id=1,
    medicine_name="Vitamin D",
    reminder_date="2026-12-04",
    reminder_time="09:00"
)

print(reminder)


# Test 2: Schedule another reminder
print("\nTEST 2: ADD ANOTHER REMINDER")

schedule_reminder(
    101, 2, "Paracetamol", "2026-12-04", "14:00"
)

print(get_reminders(101))


# Test 3: Mark reminder as taken
print("\nTEST 3: UPDATE STATUS")

updated = update_reminder_status(101, 1, "taken")
print(updated)


# Test 4: Mark another reminder as missed
print("\nTEST 4: MARK AS MISSED")

updated = update_reminder_status(101, 2, "missed")
print(updated)


# Test 5: Retrieve all reminders
print("\nTEST 5: GET ALL REMINDERS")

print(get_reminders(101))


# Test 6: Delete a reminder
print("\nTEST 6: DELETE REMINDER")

print(delete_reminder(101, 2))


# Test 7: Check remaining reminders
print("\nTEST 7: FINAL REMINDERS")

print(get_reminders(101))


# Test 8: Invalid status
print("\nTEST 8: VALIDATION")

try:
    update_reminder_status(101, 1, "completed")
except ValueError as error:
    print("Invalid status caught:", error)


print("\nALL REMINDER TESTS COMPLETED")
