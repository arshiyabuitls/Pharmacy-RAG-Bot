
import re

REQUIRED_FIELDS = {
    "Patient name": [
        r"patient\s*name",
        r"name\s*of\s*patient"
    ],
    "Medicine name": [
        r"medicine\s*name",
        r"drug\s*name",
        r"medication\s*name"
    ],
    "Dosage or strength": [
        r"dosage",
        r"strength"
    ],
    "Instructions for use": [
        r"instructions",
        r"directions",
        r"frequency"
    ],
    "Prescriber details": [
        r"prescriber",
        r"doctor",
        r"physician"
    ],
    "Prescription date": [
        r"prescription\s*date",
        r"date"
    ]
}


def check_prescription(prescription_text):
    missing_fields = []

    text = prescription_text.lower()

    for field, patterns in REQUIRED_FIELDS.items():
        found = any(
            re.search(pattern, text)
            for pattern in patterns
        )

        if not found:
            missing_fields.append(field)

    if missing_fields:
        status = "REVIEW REQUIRED"
    else:
        status = "FIELDS DETECTED — VERIFICATION REQUIRED"

    return {
        "status": status,
        "missing_fields": missing_fields
    }


if __name__ == "__main__":
    sample = """
    Patient name: Example Patient
    Medicine name: Example Medicine
    Strength: Not provided
    Instructions: As directed
    Prescriber: Example Doctor
    Prescription date: 2026-10-09
    """

    result = check_prescription(sample)

    print("Status:", result["status"])
    print("Fields requiring attention:")
    if result["missing_fields"]:
        for field in result["missing_fields"]:
            print("-", field)
    else:
        print("No required field labels missing.")