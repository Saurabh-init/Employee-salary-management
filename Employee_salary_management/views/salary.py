import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from models.salary import calculate_net, validate_salary

class SalaryForm(tk.Toplevel):
    def __init__(self, parent, app, salary=None):
        super().__init__(parent)
        self.app = app
        self.salary = salary
        self.result = False
        self.title("Edit Salary" if salary else "Process Salary")
        self.geometry("650x680")
        self.minsize(600, 620)
        self.transient(parent)
        self.grab_set()
        self.configure(bg="#f6f7f9")
        self.vars = {}
        self._build()
        if salary:
            self._load(salary)
        else:
            self._set_next_id()

    def _build(self):
        outer = ttk.Frame(self, style="Dialog.TFrame", padding=28)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text=self.title(), style="DialogTitle.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Net salary is calculated automatically.", style="Subtitle.TLabel").pack(anchor="w", pady=(5,20))

        form = ttk.Frame(outer, style="Dialog.TFrame")
        form.pack(fill="both", expand=True)

        self.add_field(form, "Salary ID", "salary_id", 0, 0)
        self.add_field(form, "Payment Month", "month", 0, 1)

        ttk.Label(form, text="Employee", style="Field.TLabel").grid(row=2, column=0, sticky="w", pady=(0,6))
        employees = self.app.db.get_employees()
        self.employee_map = {f"{e['employee_id']} — {e['name']}": e for e in employees}
        self.employee_var = tk.StringVar()
        combo = ttk.Combobox(form, textvariable=self.employee_var, values=list(self.employee_map.keys()), state="readonly", style="Modern.TCombobox")
        combo.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0,14))
        combo.bind("<<ComboboxSelected>>", self.employee_changed)

        for row, pair in enumerate([
            (("Basic Salary","basic_salary"),("Allowances","allowances")),
            (("Bonus","bonus"),("Deductions","deductions")),
        ], start=2):
            for col, (label,key) in enumerate(pair):
                self.add_field(form, label, key, row, col)

        ttk.Label(form, text="Payment Status", style="Field.TLabel").grid(row=10, column=0, sticky="w", pady=(0,6))
        self.status = tk.StringVar(value="Pending")
        ttk.Combobox(form, textvariable=self.status, values=("Pending","Processing","Paid"), state="readonly", style="Modern.TCombobox").grid(row=11, column=0, sticky="ew", padx=(0,12), pady=(0,18))

        netbox = ttk.Frame(form, style="Net.TFrame", padding=(18,14))
        netbox.grid(row=11, column=1, sticky="ew", pady=(0,18))
        ttk.Label(netbox, text="NET SALARY", style="CardLabel.TLabel").pack(anchor="w")
        self.net_label = ttk.Label(netbox, text="₹0.00", style="Net.TLabel")
        self.net_label.pack(anchor="w", pady=(3,0))

        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)

        for key in ("basic_salary","allowances","bonus","deductions"):
            self.vars[key].trace_add("write", lambda *_: self.update_net())

        buttons = ttk.Frame(outer, style="Dialog.TFrame")
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Cancel", command=self.destroy, style="Secondary.TButton").pack(side="right", padx=(8,0))
        ttk.Button(buttons, text="Save Salary", command=self.save, style="Primary.TButton").pack(side="right")

    def add_field(self, parent, label, key, row, col):
        box = ttk.Frame(parent, style="Dialog.TFrame")
        box.grid(row=row*2, column=col, sticky="ew", padx=(0 if col==0 else 12, 12 if col==0 else 0), pady=(0,0))
        ttk.Label(box, text=label, style="Field.TLabel").pack(anchor="w", pady=(0,6))
        var = tk.StringVar()
        self.vars[key] = var
        state = "readonly" if key == "salary_id" else "normal"
        ttk.Entry(box, textvariable=var, style="Modern.TEntry", state=state).pack(fill="x", ipady=8)
        parent.rowconfigure(row*2+1, minsize=12)

    def _set_next_id(self):
        self.vars["salary_id"].set("SAL-" + datetime.now().strftime("%Y%m%d%H%M%S%f")[-10:])
        self.vars["month"].set(datetime.now().strftime("%Y-%m"))
        self.vars["allowances"].set("0")
        self.vars["bonus"].set("0")
        self.vars["deductions"].set("0")

    def _load(self, x):
        for key in self.vars:
            self.vars[key].set(str(x.get(key,"")))
        self.status.set(x.get("status","Pending"))
        self.employee_var.set(f"{x.get('employee_id','')} — {x.get('employee_name','')}")
        self.update_net()

    def employee_changed(self, _=None):
        e = self.employee_map.get(self.employee_var.get())
        if e:
            self.vars["basic_salary"].set(str(e.get("basic_salary",0)))

    def update_net(self):
        try:
            n = calculate_net(
                self.vars["basic_salary"].get() or 0,
                self.vars["allowances"].get() or 0,
                self.vars["bonus"].get() or 0,
                self.vars["deductions"].get() or 0,
            )
            self.net_label.config(text=f"₹{n:,.2f}")
        except (ValueError, TypeError):
            self.net_label.config(text="₹0.00")

    def save(self):
        e = self.employee_map.get(self.employee_var.get())
        if not e and self.salary:
            e = self.app.db.get_employee(self.salary.get("employee_id",""))
        if not e:
            messagebox.showwarning("Select employee", "Please select an employee.", parent=self)
            return

        try:
            data = {
                "salary_id": self.vars["salary_id"].get().strip(),
                "employee_id": e["employee_id"],
                "employee_name": e["name"],
                "department": e.get("department",""),
                "month": self.vars["month"].get().strip(),
                "basic_salary": float(self.vars["basic_salary"].get()),
                "allowances": float(self.vars["allowances"].get() or 0),
                "bonus": float(self.vars["bonus"].get() or 0),
                "deductions": float(self.vars["deductions"].get() or 0),
                "status": self.status.get(),
            }
            data["net_salary"] = calculate_net(data["basic_salary"], data["allowances"], data["bonus"], data["deductions"])
        except (ValueError, TypeError):
            messagebox.showwarning("Invalid salary", "All salary values must be valid numbers.", parent=self)
            return

        ok, msg = validate_salary(data)
        if not ok:
            messagebox.showwarning("Check details", msg, parent=self)
            return

        try:
            if self.salary:
                self.app.db.update_salary(self.salary["salary_id"], data)
            else:
                if self.app.db.get_salary(data["salary_id"]):
                    raise ValueError("That Salary ID already exists.")
                self.app.db.add_salary(data)
            self.result = True
            self.destroy()
        except Exception as exc:
            messagebox.showerror("Could not save salary", str(exc), parent=self)

class SalaryPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, style="Page.TFrame")
        self.app = app
        self.search_var = tk.StringVar()
        self.status_var = tk.StringVar(value="All Statuses")
        self.month_var = tk.StringVar(value="All Months")
        self.selected_salary_id = None
        self._build()

    def _build(self):
        top = ttk.Frame(self, style="Page.TFrame")
        top.pack(fill="x", pady=(0,20))
        box = ttk.Frame(top, style="Page.TFrame")
        box.pack(side="left")
        ttk.Label(box, text="Salary", style="Title.TLabel").pack(anchor="w")
        ttk.Label(box, text="Process, review and maintain salary payments.", style="Subtitle.TLabel").pack(anchor="w", pady=(5,0))
        ttk.Button(top, text="+  Process Salary", command=self.add_salary, style="Primary.TButton").pack(side="right")

        filters = ttk.Frame(self, style="Toolbar.TFrame", padding=12)
        filters.pack(fill="x", pady=(0,16))
        ttk.Label(filters, text="Search", style="Field.TLabel").pack(side="left", padx=(4,8))
        entry = ttk.Entry(filters, textvariable=self.search_var, style="Search.TEntry", width=28)
        entry.pack(side="left", ipady=7)
        entry.bind("<KeyRelease>", lambda e: self.refresh())
        ttk.Combobox(filters, textvariable=self.status_var, values=("All Statuses","Pending","Processing","Paid"), state="readonly", width=15, style="Modern.TCombobox").pack(side="left", padx=12)
        ttk.Combobox(filters, textvariable=self.month_var, values=self.month_values(), state="readonly", width=14, style="Modern.TCombobox").pack(side="left")
        ttk.Button(filters, text="Apply", command=self.refresh, style="Secondary.TButton").pack(side="left", padx=8)

        tablebox = ttk.Frame(self, style="Card.TFrame", padding=16)
        tablebox.pack(fill="both", expand=True)
        cols = ("id","employee","month","basic","allow","bonus","ded","net","status")
        self.tree = ttk.Treeview(tablebox, columns=cols, show="headings", style="Modern.Treeview")
        labels = {
            "id":"Salary ID","employee":"Employee","month":"Month","basic":"Basic",
            "allow":"Allowances","bonus":"Bonus","ded":"Deductions","net":"Net Salary","status":"Status"
        }
        widths = {"id":115,"employee":170,"month":90,"basic":105,"allow":105,"bonus":90,"ded":105,"net":115,"status":95}
        for c in cols:
            self.tree.heading(c, text=labels[c])
            self.tree.column(c, width=widths[c], anchor="w")
        self.tree.pack(fill="both", expand=True, side="left")
        scroll = ttk.Scrollbar(tablebox, orient="vertical", command=self.tree.yview)
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_selected)

        bottom = ttk.Frame(self, style="Page.TFrame")
        bottom.pack(fill="x", pady=(8,0))
        ttk.Label(bottom, text="Double-click a salary row to edit it.", style="Hint.TLabel").pack(side="left")
        ttk.Button(bottom, text="Delete Selected", command=self.delete_selected, style="Danger.TButton").pack(side="right")

    def month_values(self):
        months = {"All Months"}
        try:
            for x in self.app.db.get_salaries():
                if x.get("month"): months.add(x["month"])
        except Exception:
            pass
        return ["All Months"] + sorted(months - {"All Months"}, reverse=True)

    def refresh(self):
        try:
            self.tree.delete(*self.tree.get_children())
            for x in self.app.db.get_salaries(self.search_var.get(), self.status_var.get(), self.month_var.get()):
                money = lambda k: f"₹{float(x.get(k,0)):,.2f}"
                self.tree.insert("", "end", iid=str(x["_id"]), values=(
                    x.get("salary_id",""), x.get("employee_name",""), x.get("month",""),
                    money("basic_salary"), money("allowances"), money("bonus"),
                    money("deductions"), money("net_salary"), x.get("status","")
                ))
        except Exception as exc:
            self.app.show_error("Salary", str(exc))

    def on_row_selected(self, _event=None):
        selection = self.tree.selection()
        if selection:
            values = self.tree.item(selection[0]).get("values", ())
            self.selected_salary_id = str(values[0]) if values else None
        else:
            self.selected_salary_id = None

    def selected(self):
        if not self.selected_salary_id:
            messagebox.showinfo(
                "Select salary",
                "Please click a salary row first.",
                parent=self
            )
            return None
        record = self.app.db.get_salary(self.selected_salary_id)
        if record is None:
            self.selected_salary_id = None
            messagebox.showerror("Salary not found", "The selected salary record no longer exists.", parent=self)
            self.refresh()
            return None
        return record

    def add_salary(self):
        if not self.app.db.get_employees():
            messagebox.showinfo("No employees", "Add an employee before processing salary.", parent=self)
            return
        dialog = SalaryForm(self, self.app)
        self.wait_window(dialog)
        if dialog.result:
            self.refresh()
            self.app.refresh_dashboard()
            self.app.toast("Salary record saved.")

    def edit_selected(self, event=None):
        x = self.selected()
        if not x: return
        dialog = SalaryForm(self, self.app, x)
        self.wait_window(dialog)
        if dialog.result:
            self.selected_salary_id = x["salary_id"]
            self.refresh()
            self.app.refresh_dashboard()
            self.toast_if_needed()

    def toast_if_needed(self):
        self.app.toast("Salary record updated.")

    def delete_selected(self):
        x = self.selected()
        if not x: return
        if messagebox.askyesno("Delete salary", f"Delete salary record {x.get('salary_id','')}?", parent=self):
            try:
                result = self.app.db.delete_salary(x["salary_id"])
                if result.deleted_count != 1:
                    raise RuntimeError("MongoDB did not delete the salary record.")
                self.selected_salary_id = None
                self.refresh()
                self.app.refresh_dashboard()
                self.app.toast("Salary record deleted.")
                messagebox.showinfo("Salary deleted", f"{x['salary_id']} was deleted successfully.", parent=self)
            except Exception as exc:
                self.app.show_error("Delete failed", str(exc))
