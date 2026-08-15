import tkinter as tk
from tkinter import ttk
from datetime import datetime

class DashboardPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, style="Page.TFrame")
        self.app = app
        self._build()

    def _build(self):
        header = ttk.Frame(self, style="Page.TFrame")
        header.pack(fill="x", pady=(0, 24))
        ttk.Label(header, text="Good morning", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Here's your salary overview.", style="Subtitle.TLabel").pack(anchor="w", pady=(5,0))

        self.cards = []
        cards = ttk.Frame(self, style="Page.TFrame")
        cards.pack(fill="x", pady=(0, 28))
        for title, key in [
            ("Total Employees", "employees"),
            ("Total Payroll", "payroll"),
            ("Paid This Month", "paid"),
            ("Pending Payments", "pending"),
        ]:
            card = ttk.Frame(cards, style="Stat.TFrame", padding=(20, 18))
            card.pack(side="left", fill="both", expand=True, padx=(0, 12))
            ttk.Label(card, text=title, style="CardLabel.TLabel").pack(anchor="w")
            value = ttk.Label(card, text="—", style="StatValue.TLabel")
            value.pack(anchor="w", pady=(8,0))
            self.cards.append((key, value))

        body = ttk.Frame(self, style="Page.TFrame")
        body.pack(fill="both", expand=True)

        left = ttk.Frame(body, style="Card.TFrame", padding=20)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        ttk.Label(left, text="Recent Salary Payments", style="Section.TLabel").pack(anchor="w", pady=(0,14))
        cols = ("employee", "month", "net", "status")
        self.recent = ttk.Treeview(left, columns=cols, show="headings", height=9, style="Modern.Treeview")
        headings = {"employee":"Employee", "month":"Month", "net":"Net Salary", "status":"Status"}
        widths = {"employee":180, "month":100, "net":120, "status":100}
        for c in cols:
            self.recent.heading(c, text=headings[c])
            self.recent.column(c, width=widths[c], anchor="w")
        self.recent.pack(fill="both", expand=True)

        right = ttk.Frame(body, style="Card.TFrame", padding=20)
        right.pack(side="right", fill="both", expand=True)
        ttk.Label(right, text="Department Salary Overview", style="Section.TLabel").pack(anchor="w", pady=(0,14))
        self.dept = ttk.Treeview(right, columns=("department","count","total"), show="headings", height=9, style="Modern.Treeview")
        self.dept.heading("department", text="Department")
        self.dept.heading("count", text="Employees")
        self.dept.heading("total", text="Payroll")
        self.dept.column("department", width=170, anchor="w")
        self.dept.column("count", width=90, anchor="w")
        self.dept.column("total", width=130, anchor="w")
        self.dept.pack(fill="both", expand=True)

    def refresh(self):
        month = datetime.now().strftime("%Y-%m")
        try:
            e, payroll, paid, pending = self.app.db.dashboard_stats(month)
            values = {
                "employees": str(e),
                "payroll": f"₹{payroll:,.2f}",
                "paid": f"₹{paid:,.2f}",
                "pending": str(pending),
            }
            for key, label in self.cards:
                label.config(text=values[key])

            for tree in (self.recent, self.dept):
                tree.delete(*tree.get_children())

            for item in self.app.db.recent_salaries():
                self.recent.insert("", "end", values=(
                    item.get("employee_name",""),
                    item.get("month",""),
                    f"₹{float(item.get('net_salary',0)):,.2f}",
                    item.get("status",""),
                ))
            for item in self.app.db.department_overview(month):
                self.dept.insert("", "end", values=(
                    item.get("_id","Unknown"),
                    item.get("count",0),
                    f"₹{float(item.get('total',0)):,.2f}",
                ))
        except Exception as exc:
            self.app.show_error("Dashboard", str(exc))
