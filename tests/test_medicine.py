
from backend.services.medicine.medicine_service import (
    add_medicine,
    get_medicines,
    update_medicine,
    delete_medicine
)

# Test 1: Add medicine
print("\nTEST 1: ADD MEDICINE")

medicine = add_medicine(
    patient_id=101,
    name="Vitamin D",
    dosage="1000 IU",
    frequency="Once daily",
    start_date="2026-12-03",
    end_date="2027-01-03"
)

print(medicine)


# Test 2: Add another medicine
print("\nTEST 2: ADD ANOTHER MEDICINE")

add_medicine(
    101,
    "Paracetamol",
    "500 mg",
    "Twice daily"
)

print(get_medicines(101))


# Test 3: Update medicine
print("\nTEST 3: UPDATE MEDICINE")

updated = update_medicine(
    101,
    1,
    {"dosage": "2000 IU"}
)

print(updated)


# Test 4: Retrieve medicines
print("\nTEST 4: GET ALL MEDICINES")

print(get_medicines(101))


# Test 5: Delete medicine
print("\nTEST 5: DELETE MEDICINE")

print(delete_medicine(101, 2))


# Test 6: Check remaining medicines
print("\nTEST 6: CHECK REMAINING MEDICINES")

print(get_medicines(101))


# Test 7: Check invalid medicine
print("\nTEST 7: VALIDATION")

try:
    add_medicine(101, "", "500 mg", "Once daily")
except ValueError as error:
    print("Invalid medicine caught:", error)


print("\nALL MEDICINE TESTS COMPLETED")
