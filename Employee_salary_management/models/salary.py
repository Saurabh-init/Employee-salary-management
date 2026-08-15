def calculate_net(basic, allowances, bonus, deductions):
    return float(basic) + float(allowances) + float(bonus) - float(deductions)

def validate_salary(data):
    required = ("salary_id", "employee_id", "employee_name", "month", "status")
    for field in required:
        if not str(data.get(field, "")).strip():
            return False, f"{field.replace('_', ' ').title()} is required."

    try:
        basic = float(data.get("basic_salary", 0))
        allowances = float(data.get("allowances", 0))
        bonus = float(data.get("bonus", 0))
        deductions = float(data.get("deductions", 0))
        if min(basic, allowances, bonus, deductions) < 0:
            return False, "Salary values cannot be negative."
    except (ValueError, TypeError):
        return False, "Salary values must be valid numbers."

    return True, ""
