import tkinter as tk
from tkinter import messagebox, ttk
import requests
from datetime import datetime, timedelta

API_BASE = "http://127.0.0.1:5000"


class AdminLoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Admin Login")

        tk.Label(self, text="Admin Login", font=("Arial", 16, "bold")).grid(
            row=0, column=0, columnspan=2, pady=10
        )

        tk.Label(self, text="Username:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        tk.Label(self, text="Password:").grid(row=2, column=0, sticky="e", padx=5, pady=5)

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        tk.Entry(self, textvariable=self.username_var).grid(row=1, column=1, padx=5, pady=5)
        tk.Entry(self, textvariable=self.password_var, show="*").grid(row=2, column=1, padx=5, pady=5)

        tk.Button(self, text="Login", width=12, command=self.login).grid(
            row=3, column=0, padx=5, pady=10
        )
        tk.Button(self, text="Create Account", width=12, command=self.open_register).grid(
            row=3, column=1, padx=5, pady=10
        )

    def login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Username and password are required.")
            return

        data = {"username": username, "password": password}

        try:
            resp = requests.post(f"{API_BASE}/login", json=data)
            if resp.status_code == 200:
                user = resp.json()
                self.open_dashboard(user)
            else:
                messagebox.showerror("Error", resp.json().get("error", "Login failed."))
        except Exception as e:
            messagebox.showerror("Error", f"Server error: {e}")

    def open_register(self):
        AdminRegisterDialog(self)

    def open_dashboard(self, admin_user):
        self.withdraw()
        dashboard = AdminMainWindow(self, admin_user)
        dashboard.protocol("WM_DELETE_WINDOW", self.on_dashboard_close)

    def on_dashboard_close(self):
        self.destroy()


class AdminRegisterDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Admin Registration")

        labels = [
            "First Name:",
            "Last Name:",
            "Username:",
            "Address:",
            "Phone:",
            "Password:",
            "Confirm Password:",
        ]
        self.vars = [tk.StringVar() for _ in labels]

        for i, text in enumerate(labels):
            tk.Label(self, text=text).grid(row=i, column=0, sticky="e", padx=5, pady=5)
            show = "*" if "Password" in text else None
            tk.Entry(self, textvariable=self.vars[i], show=show).grid(row=i, column=1, padx=5, pady=5)

        tk.Button(self, text="Create Account", command=self.create_account).grid(
            row=len(labels), column=0, columnspan=2, pady=10
        )

    def create_account(self):
        first_name, last_name, username, address, phone, password, confirm = [
            v.get().strip() for v in self.vars
        ]

        if not all([first_name, last_name, username, address, phone, password, confirm]):
            messagebox.showerror("Error", "All fields are required.")
            return

        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match.")
            return

        data = {
            "first_name": first_name,
            "last_name": last_name,
            "username": username,
            "address": address,
            "phone": phone,
            "password": password,
            "confirm_password": confirm,
        }

        try:
            resp = requests.post(f"{API_BASE}/register", json=data)
            if resp.status_code == 201:
                messagebox.showinfo("Success", "Admin account created.")
                self.destroy()
            else:
                messagebox.showerror("Error", resp.json().get("error", "Registration failed."))
        except Exception as e:
            messagebox.showerror("Error", f"Server error: {e}")


class AdminMainWindow(tk.Toplevel):
    def __init__(self, master, admin_user):
        super().__init__(master)
        self.title(f"Admin Dashboard - {admin_user['username']}")
        self.admin_user = admin_user

        tk.Label(self, text="Admin Dashboard", font=("Arial", 16, "bold")).pack(pady=10)

        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame,
            text="Manage Weekly Schedule",
            width=22,
            command=self.open_week_scheduler,
        ).grid(row=0, column=0, padx=5, pady=5)

        # Placeholders for later features (approvals, change requests)
        tk.Button(
            btn_frame,
            text="View Pending Signups",
            width=22,
            state="disabled",
        ).grid(row=1, column=0, padx=5, pady=5)
        tk.Button(
            btn_frame,
            text="View Change Requests",
            width=22,
            state="disabled",
        ).grid(row=2, column=0, padx=5, pady=5)

        tk.Button(self, text="Close", command=self.close_all).pack(pady=10)

    def open_week_scheduler(self):
        WeekSchedulerWindow(self)

    def close_all(self):
        self.master.destroy()


class WeekSchedulerWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Weekly Scheduler")

        self.days = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
        ]
        self.day_frames = {}
        self.shift_lists = {}
        self.start_vars = {}
        self.end_vars = {}
        self.site_vars = {}
        self.site_menus = {}

        tk.Label(self, text="Select Week:", font=("Arial", 12)).pack(pady=5)
        self.week_combo = ttk.Combobox(self, state="readonly", width=25)
        self.week_combo.pack(pady=5)
        self.week_combo.bind("<<ComboboxSelected>>", self.load_week_shifts)

        top_frame = tk.Frame(self)
        top_frame.pack(pady=5)

        tk.Button(top_frame, text="Create New Week", command=self.create_new_week).pack(
            side=tk.LEFT, padx=5
        )

        self.grid_frame = tk.Frame(self)
        self.grid_frame.pack(pady=10)

        for i, day in enumerate(self.days):
            frame = tk.LabelFrame(self.grid_frame, text=day, padx=5, pady=5)
            frame.grid(row=0, column=i, padx=5, pady=5)
            self.day_frames[day] = frame

            shift_list = tk.Listbox(frame, width=22, height=10)
            shift_list.pack()
            self.shift_lists[day] = shift_list

            # Site dropdown
            tk.Label(frame, text="Site:").pack()
            site_var = tk.StringVar()
            site_menu = ttk.Combobox(frame, textvariable=site_var, state="readonly", width=20)
            site_menu.pack()
            self.site_vars[day] = site_var
            self.site_menus[day] = site_menu

            # Start time
            tk.Label(frame, text="Start:").pack()
            start_var = tk.StringVar()
            start_menu = ttk.Combobox(
                frame, textvariable=start_var, values=self.generate_times(), width=10
            )
            start_menu.pack()
            self.start_vars[day] = start_var

            # End time
            tk.Label(frame, text="End:").pack()
            end_var = tk.StringVar()
            end_menu = ttk.Combobox(
                frame, textvariable=end_var, values=self.generate_times(), width=10
            )
            end_menu.pack()
            self.end_vars[day] = end_var

            tk.Button(frame, text="Add Shift", command=lambda d=day: self.add_shift(d)).pack(
                pady=5
            )

        self.weeks = []
        self.sites = []
        self.load_weeks()
        self.load_sites()

    def generate_times(self):
        times = []
        for h in range(6, 23):
            times.append(f"{h:02d}:00")
            times.append(f"{h:02d}:30")
        return times

    def load_weeks(self):
        try:
            resp = requests.get(f"{API_BASE}/weeks")
            if resp.status_code == 200:
                self.weeks = resp.json()
                self.week_combo["values"] = [
                    f"{w['id']} - {w['week_start']}" for w in self.weeks
                ]
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load weeks: {e}")

    def load_sites(self):
        try:
            resp = requests.get(f"{API_BASE}/sites")
            if resp.status_code == 200:
                self.sites = resp.json()
                site_names = [f"{s['id']} - {s['site_name']}" for s in self.sites]
                for menu in self.site_menus.values():
                    menu["values"] = site_names
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load sites: {e}")

    def create_new_week(self):
        WeekCreateDialog(self, on_created=self.on_week_created)

    def on_week_created(self):
        self.load_weeks()

    def load_week_shifts(self, event=None):
        for lst in self.shift_lists.values():
            lst.delete(0, tk.END)

        if not self.week_combo.get():
            return

        week_id = int(self.week_combo.get().split(" - ")[0])

        try:
            resp = requests.get(f"{API_BASE}/weeks/{week_id}/shifts")
            if resp.status_code == 200:
                shifts = resp.json()
                for shift in shifts:
                    day_name = self.days[
                        datetime.strptime(shift["date"], "%Y-%m-%d").weekday()
                    ]
                    entry = (
                        f"{shift['start_time']} - {shift['end_time']} "
                        f"(Site {shift['site_id']})"
                    )
                    self.shift_lists[day_name].insert(tk.END, entry)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load shifts: {e}")

    def add_shift(self, day):
        if not self.week_combo.get():
            messagebox.showerror("Error", "Select a week first.")
            return

        week_id = int(self.week_combo.get().split(" - ")[0])
        week_start_str = self.week_combo.get().split(" - ")[1]

        try:
            week_start = datetime.strptime(week_start_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Invalid week start date format.")
            return

        day_index = self.days.index(day)
        date = (week_start + timedelta(days=day_index)).strftime("%Y-%m-%d")

        start = self.start_vars[day].get()
        end = self.end_vars[day].get()

        if not start or not end:
            messagebox.showerror("Error", "Select start and end times.")
            return

        # Get selected site for this day
        site_choice = self.site_vars[day].get()
        if not site_choice:
            messagebox.showerror("Error", "Select a site.")
            return

        site_id = int(site_choice.split(" - ")[0])

        data = {
            "week_id": week_id,
            "site_id": site_id,
            "date": date,
            "start_time": start,
            "end_time": end,
            "max_volunteers": 5,
        }

        try:
            resp = requests.post(f"{API_BASE}/shifts", json=data)
            if resp.status_code == 201:
                self.shift_lists[day].insert(
                    tk.END, f"{start} - {end} (Site {site_id})"
                )
            else:
                messagebox.showerror(
                    "Error", resp.json().get("error", "Failed to add shift.")
                )
        except Exception as e:
            messagebox.showerror("Error", f"Server error: {e}")


class WeekCreateDialog(tk.Toplevel):
    def __init__(self, master, on_created=None):
        super().__init__(master)
        self.title("Create Week")
        self.on_created = on_created

        tk.Label(self, text="Week Start (YYYY-MM-DD):").grid(
            row=0, column=0, sticky="e", padx=5, pady=5
        )
        tk.Label(self, text="Finalization Deadline (YYYY-MM-DD):").grid(
            row=1, column=0, sticky="e", padx=5, pady=5
        )

        self.week_start_var = tk.StringVar()
        self.deadline_var = tk.StringVar()

        tk.Entry(self, textvariable=self.week_start_var).grid(
            row=0, column=1, padx=5, pady=5
        )
        tk.Entry(self, textvariable=self.deadline_var).grid(
            row=1, column=1, padx=5, pady=5
        )

        tk.Button(self, text="Create Week", command=self.create_week).grid(
            row=2, column=0, columnspan=2, pady=10
        )

    def create_week(self):
        week_start = self.week_start_var.get().strip()
        deadline = self.deadline_var.get().strip()

        if not week_start or not deadline:
            messagebox.showerror("Error", "Both fields are required.")
            return

        data = {"week_start": week_start, "finalization_deadline": deadline}

        try:
            resp = requests.post(f"{API_BASE}/weeks", json=data)
            if resp.status_code == 201:
                messagebox.showinfo("Success", "Week created successfully.")
                if self.on_created:
                    self.on_created()
                self.destroy()
            else:
                messagebox.showerror(
                    "Error", resp.json().get("error", "Failed to create week.")
                )
        except Exception as e:
            messagebox.showerror("Error", f"Server error: {e}")


if __name__ == "__main__":
    app = AdminLoginWindow()
    app.mainloop()