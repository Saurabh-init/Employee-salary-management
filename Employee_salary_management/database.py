from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError
from datetime import datetime

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "employee_salary_db"

class Database:
    def __init__(self, uri=MONGO_URI, db_name=DB_NAME):
        self.client = MongoClient(uri, serverSelectionTimeoutMS=2500)
        self.db = self.client[db_name]
        self.employees = self.db["employees"]
        self.salaries = self.db["salaries"]

    def connect(self):
        self.client.admin.command("ping")
        self.employees.create_index([("employee_id", ASCENDING)], unique=True)
        self.employees.create_index([("name", ASCENDING)])
        self.employees.create_index([("department", ASCENDING)])
        self.salaries.create_index([("salary_id", ASCENDING)], unique=True)
        self.salaries.create_index([("employee_id", ASCENDING)])
        self.salaries.create_index([("month", DESCENDING)])
        return True

    def close(self):
        self.client.close()

    # ---------- Employee CRUD ----------
    def add_employee(self, data):
        data = dict(data)
        data["created_at"] = datetime.utcnow()
        return self.employees.insert_one(data)

    def get_employees(self, search="", department="", status=""):
        query = {}
        if search.strip():
            s = search.strip()
            query["$or"] = [
                {"employee_id": {"$regex": s, "$options": "i"}},
                {"name": {"$regex": s, "$options": "i"}},
                {"department": {"$regex": s, "$options": "i"}},
            ]
        if department and department != "All Departments":
            query["department"] = department
        if status and status != "All Statuses":
            query["status"] = status
        return list(self.employees.find(query).sort("name", ASCENDING))

    def get_employee(self, employee_id):
        return self.employees.find_one({"employee_id": employee_id})

    def update_employee(self, employee_id, data):
        data = dict(data)
        data["updated_at"] = datetime.utcnow()
        return self.employees.update_one({"employee_id": employee_id}, {"$set": data})

    def delete_employee(self, employee_id):
        self.salaries.delete_many({"employee_id": employee_id})
        return self.employees.delete_one({"employee_id": employee_id})

    # ---------- Salary CRUD ----------
    def add_salary(self, data):
        data = dict(data)
        data["created_at"] = datetime.utcnow()
        return self.salaries.insert_one(data)

    def get_salaries(self, search="", status="", month=""):
        query = {}
        if search.strip():
            s = search.strip()
            query["$or"] = [
                {"salary_id": {"$regex": s, "$options": "i"}},
                {"employee_id": {"$regex": s, "$options": "i"}},
                {"employee_name": {"$regex": s, "$options": "i"}},
                {"department": {"$regex": s, "$options": "i"}},
            ]
        if status and status != "All Statuses":
            query["status"] = status
        if month and month != "All Months":
            query["month"] = month
        return list(self.salaries.find(query).sort([("month", DESCENDING), ("created_at", DESCENDING)]))

    def get_salary(self, salary_id):
        return self.salaries.find_one({"salary_id": salary_id})

    def update_salary(self, salary_id, data):
        data = dict(data)
        data["updated_at"] = datetime.utcnow()
        return self.salaries.update_one({"salary_id": salary_id}, {"$set": data})

    def delete_salary(self, salary_id):
        return self.salaries.delete_one({"salary_id": salary_id})

    # ---------- Dashboard ----------
    def dashboard_stats(self, month):
        total_employees = self.employees.count_documents({})
        payroll = sum(float(x.get("net_salary", 0) or 0) for x in self.salaries.find({"month": month}))
        paid = sum(float(x.get("net_salary", 0) or 0) for x in self.salaries.find({"month": month, "status": "Paid"}))
        pending = self.salaries.count_documents({"month": month, "status": "Pending"})
        return total_employees, payroll, paid, pending

    def recent_salaries(self, limit=8):
        return list(self.salaries.find().sort("created_at", DESCENDING).limit(limit))

    def department_overview(self, month):
        pipeline = [
            {"$match": {"month": month}},
            {"$group": {"_id": "$department", "total": {"$sum": "$net_salary"}, "count": {"$sum": 1}}},
            {"$sort": {"total": -1}},
        ]
        return list(self.salaries.aggregate(pipeline))
