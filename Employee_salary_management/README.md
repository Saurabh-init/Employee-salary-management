# SalaryFlow — Employee Salary Management System

A modern desktop Employee Salary Management System built with **Python Tkinter**, **PyMongo**, and **MongoDB**.

## Features

- Modern minimal desktop GUI
- Dashboard with employee/payroll statistics
- Employee CRUD
- Salary CRUD
- Employee search by ID, name, or department
- Department and employment-status filters
- Salary status filters
- Salary month filter
- Automatic net salary calculation
- Delete confirmation
- Form validation
- MongoDB indexes
- Local MongoDB backend

## Project Structure

```text
employee_salary_management/
│
├── main.py
├── database.py
├── models/
│   ├── employee.py
│   └── salary.py
├── views/
│   ├── dashboard.py
│   ├── employees.py
│   └── salary.py
├── assets/
└── README.md
```

## Requirements

- Python 3.10+
- MongoDB Community Server running locally
- PyMongo

## Install PyMongo

Open Command Prompt / PowerShell inside the project folder:

```bash
python -m pip install pymongo
```

If `python` is not recognized, try:

```bash
py -m pip install pymongo
```

## MongoDB

The application uses:

```text
mongodb://localhost:27017/
```

Database:

```text
employee_salary_db
```

Collections:

```text
employees
salaries
```

The collections and indexes are created automatically when the application starts.

No manual database creation is required.

## Run

From the project folder:

```bash
python main.py
```

or:

```bash
py main.py
```

## MongoDB Document Examples

Employee:

```json
{
  "employee_id": "EMP-001",
  "name": "Aarav Sharma",
  "email": "aarav@example.com",
  "phone": "9876543210",
  "department": "IT",
  "designation": "Software Developer",
  "basic_salary": 55000,
  "joining_date": "2026-01-10",
  "status": "Active"
}
```

Salary:

```json
{
  "salary_id": "SAL-001",
  "employee_id": "EMP-001",
  "employee_name": "Aarav Sharma",
  "department": "IT",
  "month": "2026-08",
  "basic_salary": 55000,
  "allowances": 5000,
  "bonus": 2000,
  "deductions": 1500,
  "net_salary": 60500,
  "status": "Paid"
}
```

## Net Salary

The application calculates:

```text
Net Salary = Basic Salary + Allowances + Bonus - Deductions
```

The Net Salary field is not manually editable.

## Troubleshooting

### MongoDB connection error

Make sure the MongoDB service is running.

On Windows, open:

```text
Services
```

and look for a MongoDB service.

You can also test MongoDB with:

```bash
mongosh
```

Then:

```javascript
show dbs
```

If MongoDB is not installed, install MongoDB Community Server and start the MongoDB service.

### PyMongo import error

Run:

```bash
python -m pip install pymongo
```

Then verify:

```bash
python -c "import pymongo; print(pymongo.version)"
```

## GitHub

After testing the application:

```bash
git init
git add .
git commit -m "Create SalaryFlow employee salary management system"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

Do not commit passwords, API keys, or private database credentials.
