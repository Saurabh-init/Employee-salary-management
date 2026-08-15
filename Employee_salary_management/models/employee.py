from datetime import datetime

REQUIRED_FIELDS = ("employee_id", "name", "email", "phone", "department", "designation", "basic_salary", "joining_date", "status")

def validate_employee(data):
    for field in REQUIRED_FIELDS:
        if not str(data.get(field, "")).strip():
            return False, f"{field.replace('_', ' ').title()} is required."
    try:
        salary = float(data["basic_salary"])
        if salary < 0:
            return False, "Basic salary cannot be negative."
    except (ValueError, TypeError):
        return False, "Basic salary must be a valid number."

    if "@" not in data["email"] or "." not in data["email"].split("@")[-1]:
        return False, "Enter a valid email address."

    return True, ""

def normalize_employee(data):
    result = dict(data)
    result["basic_salary"] = float(result["basic_salary"])
    result["name"] = result["name"].strip()
    result["email"] = result["email"].strip()
    result["phone"] = result["phone"].strip()
    return result
