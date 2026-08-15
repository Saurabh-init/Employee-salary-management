import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from database import Database
from views.dashboard import DashboardPage
from views.employees import EmployeesPage
from views.salary import SalaryPage

class SalaryFlowApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SalaryFlow — Employee Management")
        self.geometry("1280x800")
        self.minsize(1050, 680)
        self.configure(bg="#f6f7f9")

        self.db = Database()
        try:
            self.db.connect()
        except Exception as exc:
            messagebox.showerror(
                "MongoDB connection failed",
                "SalaryFlow could not connect to MongoDB.\n\n"
                "Make sure MongoDB is running on localhost:27017.\n\n"
                f"Details: {exc}"
            )
            self.destroy()
            return

        self._styles()
        self._build()
        self.show_page("Dashboard")
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        bg = "#f6f7f9"
        white = "#ffffff"
        text = "#17181a"
        muted = "#70757d"
        blue = "#3157d5"
        blue_light = "#eaf0ff"
        border = "#dfe3e8"
        danger = "#b83a45"

        self.colors = {"bg":bg,"white":white,"text":text,"muted":muted,"blue":blue,"blue_light":blue_light,"border":border,"danger":danger}

        style.configure("Page.TFrame", background=bg)
        style.configure("Sidebar.TFrame", background=white)
        style.configure("Card.TFrame", background=white)
        style.configure("Stat.TFrame", background=white)
        style.configure("Toolbar.TFrame", background=white)
        style.configure("Dialog.TFrame", background="#f6f7f9")
        style.configure("Net.TFrame", background=blue_light)

        style.configure("Title.TLabel", background=bg, foreground=text, font=("Segoe UI", 26, "bold"))
        style.configure("Subtitle.TLabel", background=bg, foreground=muted, font=("Segoe UI", 13))
        style.configure("Section.TLabel", background=white, foreground=text, font=("Segoe UI", 18, "bold"))
        style.configure("CardLabel.TLabel", background=white, foreground=muted, font=("Segoe UI", 11))
        style.configure("StatValue.TLabel", background=white, foreground=text, font=("Segoe UI", 26, "bold"))
        style.configure("Field.TLabel", background="#f6f7f9", foreground=text, font=("Segoe UI", 10, "bold"))
        style.configure("Hint.TLabel", background=bg, foreground=muted, font=("Segoe UI", 10))
        style.configure("DialogTitle.TLabel", background="#f6f7f9", foreground=text, font=("Segoe UI", 22, "bold"))
        style.configure("Net.TLabel", background=blue_light, foreground=blue, font=("Segoe UI", 22, "bold"))

        style.configure("Primary.TButton", background=blue, foreground="white", font=("Segoe UI", 11, "bold"), padding=(16,10), borderwidth=0)
        style.map("Primary.TButton", background=[("active","#2546b5")])
        style.configure("Secondary.TButton", background=white, foreground=text, font=("Segoe UI", 11), padding=(14,9), borderwidth=1, relief="solid")
        style.map("Secondary.TButton", background=[("active","#f0f2f5")])
        style.configure("Danger.TButton", background=white, foreground=danger, font=("Segoe UI", 10, "bold"), padding=(12,8), borderwidth=1, relief="solid")
        style.map("Danger.TButton", background=[("active","#fff2f3")])

        style.configure("Modern.TEntry", fieldbackground=white, foreground=text, bordercolor=border, lightcolor=border, darkcolor=border, padding=8)
        style.configure("Search.TEntry", fieldbackground=white, foreground=text, bordercolor=border, lightcolor=border, darkcolor=border, padding=8)
        style.configure("Modern.TCombobox", fieldbackground=white, foreground=text, bordercolor=border, padding=6)

        style.configure("Modern.Treeview", background=white, fieldbackground=white, foreground=text, rowheight=46, borderwidth=0, font=("Segoe UI", 10))
        style.configure("Modern.Treeview.Heading", background="#f7f8fa", foreground=muted, font=("Segoe UI", 10, "bold"), relief="flat", padding=(8,10))
        style.map("Modern.Treeview", background=[("selected", blue_light)], foreground=[("selected", text)])

    def _build(self):
        self.sidebar = ttk.Frame(self, width=235, style="Sidebar.TFrame")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = ttk.Frame(self.sidebar, style="Sidebar.TFrame", padding=(24,26,20,28))
        brand.pack(fill="x")
        ttk.Label(brand, text="SalaryFlow", background="#ffffff", foreground="#17181a", font=("Segoe UI", 19, "bold")).pack(anchor="w")
        ttk.Label(brand, text="Employee Management", background="#ffffff", foreground="#70757d", font=("Segoe UI", 10)).pack(anchor="w", pady=(4,0))

        nav = ttk.Frame(self.sidebar, style="Sidebar.TFrame")
        nav.pack(fill="x", padx=12)
        self.nav_buttons = {}
        for name, icon in [
            ("Dashboard","⌂"), ("Employees","♙"), ("Salary","₹"), ("Reports","▤"), ("Settings","⚙")
        ]:
            b = tk.Button(
                nav, text=f"  {icon}    {name}", anchor="w", relief="flat", bd=0,
                bg="#ffffff", fg="#535860", activebackground="#eaf0ff", activeforeground="#3157d5",
                font=("Segoe UI", 11), padx=14, pady=10, cursor="hand2",
                command=lambda n=name: self.show_page(n)
            )
            b.pack(fill="x", pady=2)
            self.nav_buttons[name] = b

        ttk.Label(self.sidebar, text="MongoDB • Local", background="#ffffff", foreground="#92979f", font=("Segoe UI", 9)).pack(side="bottom", anchor="w", padx=24, pady=24)

        self.main = ttk.Frame(self, style="Page.TFrame", padding=(32,28,32,28))
        self.main.pack(side="right", fill="both", expand=True)

        self.pages = {
            "Dashboard": DashboardPage(self.main, self),
            "Employees": EmployeesPage(self.main, self),
            "Salary": SalaryPage(self.main, self),
        }
        self.current_page = None

    def show_page(self, name):
        if name in self.pages:
            if self.current_page:
                self.current_page.pack_forget()
            self.current_page = self.pages[name]
            self.current_page.pack(fill="both", expand=True)
            self.set_active(name)
            if hasattr(self.current_page, "refresh"):
                self.current_page.refresh()
        elif name == "Reports":
            messagebox.showinfo("Reports", "Reports module is ready for extension in the next version.", parent=self)
        elif name == "Settings":
            messagebox.showinfo("Settings", "MongoDB: employee_salary_db\nHost: localhost:27017", parent=self)

    def set_active(self, name):
        for n, b in self.nav_buttons.items():
            if n == name:
                b.configure(bg=self.colors["blue_light"], fg=self.colors["blue"])
            else:
                b.configure(bg=self.colors["white"], fg="#535860")

    def refresh_dashboard(self):
        page = self.pages["Dashboard"]
        if hasattr(page, "refresh"):
            page.refresh()

    def toast(self, text):
        # Small non-blocking status message in the window title.
        self.title(f"SalaryFlow — {text}")
        self.after(1800, lambda: self.title("SalaryFlow — Employee Management"))

    def show_error(self, title, message):
        messagebox.showerror(title, message, parent=self)

    def on_close(self):
        try:
            self.db.close()
        finally:
            self.destroy()

if __name__ == "__main__":
    app = SalaryFlowApp()
    if app.winfo_exists():
        app.mainloop()
