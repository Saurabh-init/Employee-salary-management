import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from models.employee import validate_employee, normalize_employee

class EmployeeForm(tk.Toplevel):
    def __init__(self, parent, app, employee=None):
        super().__init__(parent)
        self.app = app
        self.employee = employee
        self.result = False
        self.title("Edit Employee" if employee else "Add Employee")
        self.geometry("620x610")
        self.minsize(580, 560)
        self.transient(parent)
        self.grab_set()
        self.configure(bg="#f6f7f9")
        self.vars = {}
        self._build()
        if employee:
            self._load(employee)

    def _build(self):
        outer = ttk.Frame(self, style="Dialog.TFrame", padding=28)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text=self.title(), style="DialogTitle.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Enter the employee information below.", style="Subtitle.TLabel").pack(anchor="w", pady=(5,20))

        form = ttk.Frame(outer, style="Dialog.TFrame")
        form.pack(fill="both", expand=True)

        fields = [
            ("Employee ID","employee_id"), ("Full Name","name"),
            ("Email","email"), ("Phone","phone"),
            ("Department","department"), ("Designation","designation"),
            ("Basic Salary","basic_salary"), ("Joining Date","joining_date"),
        ]
        for r, (label, key) in enumerate(fields):
            col = r % 2
            row = r // 2
            box = ttk.Frame(form, style="Dialog.TFrame")
            box.grid(row=row, column=col, sticky="ew", padx=(0 if col==0 else 12, 12 if col==0 else 0), pady=(0,14))
            ttk.Label(box, text=label, style="Field.TLabel").pack(anchor="w", pady=(0,6))
            var = tk.StringVar()
            self.vars[key] = var
            ttk.Entry(box, textvariable=var, style="Modern.TEntry").pack(fill="x", ipady=8)

        ttk.Label(form, text="Employment Status", style="Field.TLabel").grid(row=4, column=0, sticky="w", pady=(2,6))
        self.status = tk.StringVar(value="Active")
        ttk.Combobox(form, textvariable=self.status, values=("Active","Inactive"), state="readonly", style="Modern.TCombobox").grid(row=5, column=0, sticky="ew", padx=(0,12))
        ttk.Label(form, text="Use YYYY-MM-DD for joining date.", style="Hint.TLabel").grid(row=5, column=1, sticky="w")

        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)

        buttons = ttk.Frame(outer, style="Dialog.TFrame")
        buttons.pack(fill="x", pady=(12,0))
        ttk.Button(buttons, text="Cancel", command=self.destroy, style="Secondary.TButton").pack(side="right", padx=(8,0))
        ttk.Button(buttons, text="Save Employee", command=self.save, style="Primary.TButton").pack(side="right")

    def _load(self, x):
        for key in self.vars:
            self.vars[key].set(str(x.get(key,"")))
        self.status.set(x.get("status","Active"))

    def save(self):
        data = {k:v.get().strip() for k,v in self.vars.items()}
        data["status"] = self.status.get()
        ok, msg = validate_employee(data)
        if not ok:
            messagebox.showwarning("Check details", msg, parent=self)
            return
        try:
            data = normalize_employee(data)
            if self.employee:
                old_id = self.employee["employee_id"]
                if data["employee_id"] != old_id and self.app.db.get_employee(data["employee_id"]):
                    raise ValueError("That Employee ID already exists.")
                self.app.db.update_employee(old_id, data)
            else:
                if self.app.db.get_employee(data["employee_id"]):
                    raise ValueError("That Employee ID already exists.")
                self.app.db.add_employee(data)
            self.result = True
            self.destroy()
        except Exception as exc:
            messagebox.showerror("Could not save employee", str(exc), parent=self)

class EmployeesPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, style="Page.TFrame")
        self.app = app
        self.search_var = tk.StringVar()
        self.dept_var = tk.StringVar(value="All Departments")
        self.status_var = tk.StringVar(value="All Statuses")
        self.selected_employee_id = None
        self._build()

    def _build(self):
        top = ttk.Frame(self, style="Page.TFrame")
        top.pack(fill="x", pady=(0, 18))

        titlebox = ttk.Frame(top, style="Page.TFrame")
        titlebox.pack(side="left")
        ttk.Label(titlebox, text="Employees", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            titlebox,
            text="Search, manage and update employee records.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(5, 0))

        ttk.Button(
            top, text="+  Add Employee",
            command=self.add_employee,
            style="Primary.TButton"
        ).pack(side="right")

        # Search is intentionally prominent and placed before filters.
        search_box = ttk.Frame(self, style="Toolbar.TFrame", padding=(14, 12))
        search_box.pack(fill="x", pady=(0, 10))

        ttk.Label(
            search_box, text="Search Employee ID",
            style="Field.TLabel"
        ).pack(side="left", padx=(2, 8))

        self.search_entry = ttk.Entry(
            search_box,
            textvariable=self.search_var,
            style="Search.TEntry",
            width=34
        )
        self.search_entry.pack(side="left", ipady=8)
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh_and_highlight())

        ttk.Button(
            search_box, text="Search",
            command=self.refresh_and_highlight,
            style="Primary.TButton"
        ).pack(side="left", padx=(8, 5))

        ttk.Button(
            search_box, text="Clear",
            command=self.clear_search,
            style="Secondary.TButton"
        ).pack(side="left")

        filters = ttk.Frame(self, style="Page.TFrame")
        filters.pack(fill="x", pady=(0, 16))

        ttk.Label(filters, text="Department", style="Field.TLabel").pack(side="left", padx=(2, 7))
        ttk.Combobox(
            filters,
            textvariable=self.dept_var,
            values=(
                "All Departments", "IT", "HR", "Finance",
                "Sales", "Marketing", "Operations"
            ),
            state="readonly",
            width=18,
            style="Modern.TCombobox"
        ).pack(side="left")

        ttk.Label(filters, text="Status", style="Field.TLabel").pack(side="left", padx=(16, 7))
        ttk.Combobox(
            filters,
            textvariable=self.status_var,
            values=("All Statuses", "Active", "Inactive"),
            state="readonly",
            width=15,
            style="Modern.TCombobox"
        ).pack(side="left")

        ttk.Button(
            filters, text="Apply Filters",
            command=self.refresh_and_highlight,
            style="Secondary.TButton"
        ).pack(side="left", padx=10)

        tablebox = ttk.Frame(self, style="Card.TFrame", padding=16)
        tablebox.pack(fill="both", expand=True)

        cols = ("id", "name", "department", "designation", "salary", "status")
        self.tree = ttk.Treeview(
            tablebox,
            columns=cols,
            show="headings",
            style="Modern.Treeview",
            selectmode="browse"
        )

        labels = {
            "id": "Employee ID",
            "name": "Employee Name",
            "department": "Department",
            "designation": "Designation",
            "salary": "Basic Salary",
            "status": "Status"
        }

        widths = {
            "id": 125,
            "name": 190,
            "department": 125,
            "designation": 165,
            "salary": 125,
            "status": 100
        }

        for c in cols:
            self.tree.heading(c, text=labels[c])
            self.tree.column(c, width=widths[c], anchor="w")

        self.tree.pack(fill="both", expand=True, side="left")

        scroll = ttk.Scrollbar(
            tablebox,
            orient="vertical",
            command=self.tree.yview
        )
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)

        # Dedicated action bar — no double-click editing.
        actions = ttk.Frame(self, style="Page.TFrame")
        actions.pack(fill="x", pady=(10, 0))

        ttk.Label(
            actions,
            text="Select an employee to edit or delete.",
            style="Hint.TLabel"
        ).pack(side="left")

        ttk.Button(
            actions,
            text="Delete",
            command=self.delete_selected,
            style="Danger.TButton"
        ).pack(side="right")

        ttk.Button(
            actions,
            text="Edit Employee",
            command=self.edit_selected,
            style="Secondary.TButton"
        ).pack(side="right", padx=(0, 8))

        # Row selection is normal single-click only.
        self.tree.bind("<<TreeviewSelect>>", self.on_row_selected)

        # Visual highlight for ID search.
        self.tree.tag_configure(
            "search_match",
            background="#eaf0ff",
            foreground="#3157d5"
        )

    def refresh_and_highlight(self):
        self.refresh()

        query = self.search_var.get().strip().lower()
        if not query:
            return

        matches = []
        for item_id in self.tree.get_children():
            values = self.tree.item(item_id, "values")
            employee_id = str(values[0]).lower()

            # Employee ID gets priority.
            if employee_id == query:
                matches.insert(0, item_id)
            elif query in employee_id:
                matches.append(item_id)

        if matches:
            target = matches[0]
            self.tree.item(target, tags=("search_match",))
            self.tree.selection_set(target)
            self.tree.focus(target)
            self.tree.see(target)
        else:
            self.app.toast("No matching Employee ID found.")

    def refresh(self):
        try:
            old_selected = self.selected_employee_id
            self.tree.delete(*self.tree.get_children())
            self.selected_employee_id = None

            for x in self.app.db.get_employees(
                self.search_var.get(),
                self.dept_var.get(),
                self.status_var.get()
            ):
                self.tree.insert(
                    "",
                    "end",
                    iid=str(x["_id"]),
                    values=(
                        x.get("employee_id", ""),
                        x.get("name", ""),
                        x.get("department", ""),
                        x.get("designation", ""),
                        f"₹{float(x.get('basic_salary', 0)):,.2f}",
                        x.get("status", "")
                    )
                )

            if old_selected:
                for item_id in self.tree.get_children():
                    values = self.tree.item(item_id, "values")
                    if values and str(values[0]) == str(old_selected):
                        self.tree.selection_set(item_id)
                        self.tree.focus(item_id)
                        self.tree.see(item_id)
                        self.selected_employee_id = str(old_selected)
                        break
        except Exception as exc:
            self.app.show_error("Employees", str(exc))

    def clear_search(self):
        self.search_var.set("")
        self.refresh()
        self.search_entry.focus_set()

    def on_row_selected(self, _event=None):
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item.get("values", ())
            self.selected_employee_id = str(values[0]) if values else None
        else:
            self.selected_employee_id = None

    def selected(self):
        if not self.selected_employee_id:
            messagebox.showinfo(
                "Select employee",
                "Please click an employee row first.",
                parent=self
            )
            return None

        employee = self.app.db.get_employee(self.selected_employee_id)
        if employee is None:
            self.selected_employee_id = None
            messagebox.showerror(
                "Employee not found",
                "The selected employee no longer exists in MongoDB.",
                parent=self
            )
            self.refresh()
            return None

        return employee

    def add_employee(self):
        dialog = EmployeeForm(self, self.app)
        self.wait_window(dialog)

        if dialog.result:
            self.refresh()
            self.app.refresh_dashboard()
            self.app.toast("Employee added successfully.")

    def edit_selected(self):
        employee = self.selected()
        if not employee:
            return

        dialog = EmployeeForm(self, self.app, employee)
        self.wait_window(dialog)

        if dialog.result:
            self.selected_employee_id = employee["employee_id"]
            self.refresh()
            self.app.refresh_dashboard()
            self.app.toast("Employee updated successfully.")
            messagebox.showinfo(
                "Employee updated",
                f"{employee['employee_id']} was updated successfully.",
                parent=self
            )

    def delete_selected(self):
        employee = self.selected()
        if not employee:
            return

        name = employee.get("name", "this employee")

        if messagebox.askyesno(
            "Delete employee",
            f"Delete {name}?\n\nTheir salary records will also be deleted.",
            parent=self
        ):
            try:
                result = self.app.db.delete_employee(employee["employee_id"])
                if result.deleted_count != 1:
                    raise RuntimeError("MongoDB did not delete the employee record.")

                self.selected_employee_id = None
                self.refresh()
                self.app.refresh_dashboard()
                self.app.toast("Employee deleted.")
                messagebox.showinfo(
                    "Employee deleted",
                    f"{employee['employee_id']} was deleted successfully.",
                    parent=self
                )
            except Exception as exc:
                self.app.show_error("Delete failed", str(exc))
