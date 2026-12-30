
from datetime import date, timedelta


def check_medicine(
    expiry_date,
    storage_temp,
    min_temp,
    max_temp
):
    warnings = []

    # Validate the temperature range
    if min_temp > max_temp:
        return [
            "INVALID: Minimum temperature cannot exceed maximum temperature."
        ]

    # Check expiry date
    today = date.today()

    if expiry_date < today:
        warnings.append(
            "EXPIRED: This medicine is past its recorded expiry date."
        )
    elif expiry_date <= today + timedelta(days=30):
        warnings.append(
            "EXPIRY WARNING: Medicine expires within 30 days."
        )
    else:
        warnings.append(
            "Expiry check: Medicine is not within the next 30 days of expiry."
        )

    # Check storage temperature
    if storage_temp < min_temp or storage_temp > max_temp:
        warnings.append(
            "STORAGE WARNING: Recorded temperature is outside "
            "the specified storage range. Consult a pharmacist "
            "or the manufacturer before deciding whether the medicine is usable."
        )
    else:
        warnings.append(
            "Storage check: Recorded temperature is within the specified range."
        )

    return warnings