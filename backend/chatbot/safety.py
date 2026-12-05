
def check_safety(question):

    emergency_words = [
        "chest pain",
        "difficulty breathing",
        "cannot breathe",
        "unconscious",
        "severe bleeding"
    ]

    question = question.lower()

    for word in emergency_words:
        if word in question:
            return (
                "This may be a medical emergency. "
                "Please contact local emergency services "
                "or visit the nearest emergency department "
                "immediately."
            )

    return None
