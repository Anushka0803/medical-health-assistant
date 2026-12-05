
from backend.services.patient.patient_service import (
    get_patient_history,
    update_patient_history,
    add_patient_details,
    add_allergies,
    add_medical_conditions,
    add_previous_surgeries,
    add_medical_history
)

# Test 1: Add patient details
add_patient_details(
    101, "Rahul", 25, "B+", "9876543210"
)

# Test 2: Add allergies
add_allergies(101, ["Dust", "Pollen", "Peanuts"])

# Test 3: Add medical conditions
add_medical_conditions(101, ["Asthma", "Diabetes"])

# Test 4: Add previous surgeries
add_previous_surgeries(
    101,
    [{"name": "Appendix Surgery", "date": "2022-05-10"}]
)

# Test 5: Add medical history
add_medical_history(
    101, ["History of high blood pressure"]
)

# Test 6: Update medications
update_patient_history(
    101, {"medications": ["Vitamin D"]}
)

# Test 7: Retrieve complete patient record
print("\nCOMPLETE PATIENT RECORD")
print(get_patient_history(101))


# Test 8: Check invalid age
print("\nVALIDATION TESTS")

try:
    add_patient_details(102, "Rahul", -5, "B+", "9876543210")
except ValueError as error:
    print("Invalid age caught:", error)


# Test 9: Check invalid blood group
try:
    add_patient_details(103, "Rahul", 25, "X+", "9876543210")
except ValueError as error:
    print("Invalid blood group caught:", error)


# Test 10: Check invalid contact
try:
    add_patient_details(104, "Rahul", 25, "B+", "12345")
except ValueError as error:
    print("Invalid contact caught:", error)


# Test 11: Check empty allergy
try:
    add_allergies(101, [])
except ValueError as error:
    print("Empty allergy caught:", error)


print("\nALL TESTS COMPLETED")