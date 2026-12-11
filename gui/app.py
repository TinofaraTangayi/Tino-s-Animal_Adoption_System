import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
from pathlib import Path

from pawcare_backend import (
    initialize_database, AuthService, AnimalService, ApplicantService,
    AdoptionService, MedicalService, ReportService
)
from pawcare_backend.exceptions import PawCareError
from pawcare_backend.database import PROJECT_DIR


NAVY = "#17243A"
NAVY_LIGHT = "#243650"
BLUE = "#3977D5"
BG = "#F3F6FA"
WHITE = "#FFFFFF"
TEXT = "#202B3C"
MUTED = "#6B778C"
GREEN = "#25845A"
RED = "#C64C4C"
ORANGE = "#C17A27"


class PawCareApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PawCare | Animal Adoption Management")
        self.geometry("1280x800")
        self.minsize(1050, 680)
        self.configure(bg=BG)

        initialize_database()
        self.auth = AuthService()
        self.animals = AnimalService()
        self.applicants = ApplicantService()
        self.adoptions = AdoptionService()
        self.medical = MedicalService()
        self.reports = ReportService()
        self.current_user = None
        self.current_page = None
        self._configure_styles()
        self.show_login()

    def _configure_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 10),
                        background=WHITE, fieldbackground=WHITE, foreground=TEXT)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background="#E9EEF5", foreground=TEXT, relief="flat")
        style.map("Treeview", background=[("selected", "#DCE9FA")],
                  foreground=[("selected", TEXT)])
        style.configure("TCombobox", padding=6)
        style.configure("TEntry", padding=7)

    def clear(self):
        for child in self.winfo_children():
            child.destroy()

    def show_login(self):
        self.current_user = None
        self.clear()
        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True)
        panel = tk.Frame(outer, bg=WHITE, padx=48, pady=42,
                         highlightthickness=1, highlightbackground="#E1E7EF")
        panel.place(relx=.5, rely=.5, anchor="center", width=440, height=510)

        tk.Label(panel, text="🐾", font=("Segoe UI Emoji", 38),
                 bg=WHITE, fg=BLUE).pack(pady=(5, 4))
        tk.Label(panel, text="Welcome to PawCare", font=("Segoe UI", 23, "bold"),
                 bg=WHITE, fg=NAVY).pack()
        tk.Label(panel, text="Animal Adoption Management System",
                 font=("Segoe UI", 10), bg=WHITE, fg=MUTED).pack(pady=(5, 28))

        tk.Label(panel, text="Username", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        username = ttk.Entry(panel, font=("Segoe UI", 11))
        username.pack(fill="x", pady=(6, 16), ipady=5)
        tk.Label(panel, text="Password", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        password = ttk.Entry(panel, show="●", font=("Segoe UI", 11))
        password.pack(fill="x", pady=(6, 20), ipady=5)

        def login(event=None):
            try:
                self.current_user = self.auth.login(username.get(), password.get())
                self.show_shell()
            except PawCareError as exc:
                messagebox.showerror("Login failed", str(exc), parent=self)
            except Exception as exc:
                messagebox.showerror("Error", f"Could not log in: {exc}", parent=self)

        tk.Button(panel, text="Sign in", command=login, bg=BLUE, fg=WHITE,
                  activebackground=NAVY_LIGHT, activeforeground=WHITE,
                  relief="flat", cursor="hand2", font=("Segoe UI", 11, "bold"),
                  pady=11).pack(fill="x")
        tk.Label(panel, text="New adopter? Register an applicant account below.",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(pady=(22, 8))
        tk.Button(panel, text="Create applicant account", command=self.register_dialog,
                  bg=WHITE, fg=BLUE, activebackground="#EEF4FD",
                  relief="flat", cursor="hand2",
                  font=("Segoe UI", 10, "bold")).pack()
        password.bind("<Return>", login)
        username.focus_set()

    def register_dialog(self):
        win = tk.Toplevel(self)
        win.title("Applicant registration")
        win.geometry("440x570")
        win.configure(bg=WHITE)
        win.transient(self)
        win.grab_set()
        fields = {}
        labels = [("Username", "username"), ("Password (8+ characters)", "password"),
                  ("Full name", "full_name"), ("Phone", "phone"),
                  ("Email", "email"), ("Address", "address")]
        tk.Label(win, text="Create applicant account", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 17, "bold")).pack(pady=(22, 15))
        form = tk.Frame(win, bg=WHITE, padx=28)
        form.pack(fill="both", expand=True)
        for label, key in labels:
            tk.Label(form, text=label, bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(7, 2))
            entry = ttk.Entry(form, show="●" if key == "password" else "")
            entry.pack(fill="x", ipady=4)
            fields[key] = entry

        def save():
            values = {k: v.get().strip() for k, v in fields.items()}
            try:
                self.auth.register_applicant(**values)
                messagebox.showinfo("Registered", "Your applicant account has been created. You can now sign in.", parent=win)
                win.destroy()
            except PawCareError as exc:
                messagebox.showerror("Registration failed", str(exc), parent=win)
            except Exception as exc:
                messagebox.showerror("Error", str(exc), parent=win)

        tk.Button(win, text="Create account", command=save, bg=BLUE, fg=WHITE,
                  relief="flat", pady=10, font=("Segoe UI", 10, "bold")).pack(fill="x", padx=28, pady=20)

    def show_shell(self):
        self.clear()
        shell = tk.Frame(self, bg=BG)
        shell.pack(fill="both", expand=True)
        sidebar = tk.Frame(shell, bg=NAVY, width=225)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="🐾  PawCare", bg=NAVY, fg=WHITE,
                 font=("Segoe UI", 19, "bold")).pack(anchor="w", padx=20, pady=(24, 3))
        tk.Label(sidebar, text="ANIMAL SHELTER SYSTEM", bg=NAVY, fg="#AAB8CA",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=22, pady=(0, 25))

        role = self.current_user["role"]
        nav = [
            ("Dashboard", self.page_dashboard, {"admin", "staff"}),
            ("Animals", self.page_animals, {"admin", "staff", "applicant"}),
            ("Applicants", self.page_applicants, {"admin", "staff"}),
            ("Applications", self.page_applications, {"admin", "staff", "applicant"}),
            ("Adoptions", self.page_adoptions, {"admin", "staff"}),
            ("Medical records", self.page_medical, {"admin", "staff"}),
            ("User accounts", self.page_users, {"admin"}),
            ("Reports", self.page_reports, {"admin", "staff"}),
        ]
        for label, command, roles in nav:
            if role in roles:
                tk.Button(sidebar, text="   " + label, command=command,
                          anchor="w", bg=NAVY, fg="#EAF0F8",
                          activebackground=NAVY_LIGHT, activeforeground=WHITE,
                          relief="flat", cursor="hand2", padx=15, pady=11,
                          font=("Segoe UI", 10)).pack(fill="x", padx=9, pady=2)

        bottom = tk.Frame(sidebar, bg=NAVY)
        bottom.pack(side="bottom", fill="x", padx=18, pady=20)
        tk.Label(bottom, text=f"{self.current_user['username']}  ·  {role.title()}",
                 bg=NAVY, fg="#D5DEEA", font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 10))
        tk.Button(bottom, text="Log out", command=self.show_login,
                  bg="#31445F", fg=WHITE, relief="flat", pady=9,
                  cursor="hand2").pack(fill="x")

        content = tk.Frame(shell, bg=BG)
        content.pack(side="left", fill="both", expand=True)
        self.content = content
        self.page_dashboard() if role != "applicant" else self.page_animals()

    def page_frame(self, title, subtitle=""):
        for child in self.content.winfo_children():
            child.destroy()
        head = tk.Frame(self.content, bg=BG)
        head.pack(fill="x", padx=30, pady=(25, 15))
        tk.Label(head, text=title, bg=BG, fg=NAVY,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(head, text=subtitle, bg=BG, fg=MUTED,
                     font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))
        body = tk.Frame(self.content, bg=BG)
        body.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        self.current_page = body
        return body

    def card(self, parent, title, value, accent=BLUE):
        frame = tk.Frame(parent, bg=WHITE, padx=18, pady=15,
                         highlightthickness=1, highlightbackground="#E4EAF1")
        tk.Label(frame, text=title.upper(), bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(frame, text=str(value), bg=WHITE, fg=accent,
                 font=("Segoe UI", 25, "bold")).pack(anchor="w", pady=(7, 0))
        return frame

    def action_button(self, parent, text, command, color=BLUE):
        return tk.Button(parent, text=text, command=command, bg=color, fg=WHITE,
                         activebackground=NAVY_LIGHT, activeforeground=WHITE,
                         relief="flat", padx=14, pady=8, cursor="hand2",
                         font=("Segoe UI", 9, "bold"))

    def make_tree(self, parent, columns, headings=None, height=15):
        wrapper = tk.Frame(parent, bg=WHITE)
        wrapper.pack(fill="both", expand=True, pady=(12, 0))
        tree = ttk.Treeview(wrapper, columns=columns, show="headings", height=height)
        for col in columns:
            tree.heading(col, text=(headings or {}).get(col, col.replace("_", " ").title()))
            tree.column(col, width=125, anchor="w")
        yscroll = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
        xscroll = ttk.Scrollbar(wrapper, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        wrapper.rowconfigure(0, weight=1)
        wrapper.columnconfigure(0, weight=1)
        return tree

    def handle_error(self, error):
        if isinstance(error, PawCareError):
            messagebox.showerror("PawCare", str(error), parent=self)
        else:
            messagebox.showerror("Unexpected error", str(error), parent=self)

    def page_dashboard(self):
        body = self.page_frame("Dashboard", "An overview of your animal shelter.")
        try:
            data = self.reports.dashboard_summary(self.current_user)
        except Exception as exc:
            self.handle_error(exc)
            return
        cards = [
            ("Total animals", data["total_animals"], BLUE),
            ("Available", data["available_animals"], GREEN),
            ("Pending applications", data["pending_applications"], ORANGE),
            ("Successful adoptions", data["total_adoptions"], GREEN),
        ]
        grid = tk.Frame(body, bg=BG)
        grid.pack(fill="x")
        for i, (title, value, color) in enumerate(cards):
            card = self.card(grid, title, value, color)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0), pady=5)
            grid.columnconfigure(i, weight=1)
        tk.Label(body, text="Application overview", bg=BG, fg=NAVY,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(28, 10))
        summary = tk.Frame(body, bg=WHITE, padx=20, pady=18)
        summary.pack(fill="x")
        for label, key in [("Pending", "pending_applications"),
                           ("Approved", "approved_applications"),
                           ("Rejected", "rejected_applications"),
                           ("Total applicants", "total_applicants")]:
            row = tk.Frame(summary, bg=WHITE)
            row.pack(fill="x", pady=5)
            tk.Label(row, text=label, bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 10)).pack(side="left")
            tk.Label(row, text=str(data[key]), bg=WHITE, fg=NAVY,
                     font=("Segoe UI", 10, "bold")).pack(side="right")

    def page_animals(self):
        body = self.page_frame("Animals", "Browse and manage shelter animals.")
        toolbar = tk.Frame(body, bg=BG)
        toolbar.pack(fill="x")
        search = ttk.Entry(toolbar, width=30)
        search.pack(side="left", ipady=5)
        search.insert(0, "")
        status = ttk.Combobox(toolbar, values=["All", "Available", "Adopted", "Unavailable"],
                              state="readonly", width=15)
        status.set("All")
        status.pack(side="left", padx=8)
        tree = self.make_tree(body, ("animal_id", "name", "species", "breed", "age_years", "gender", "status"))
        def load():
            try:
                rows = self.animals.list_animals(
                    self.current_user, search.get(),
                    None if status.get() == "All" else status.get()
                )
                tree.delete(*tree.get_children())
                for r in rows:
                    tree.insert("", "end", values=(
                        r["animal_id"], r["name"], r["species"], r["breed"],
                        r["age_years"], r["gender"], r["status"]
                    ))
            except Exception as exc:
                self.handle_error(exc)
        self.action_button(toolbar, "Search", load).pack(side="left", padx=4)
        if self.current_user["role"] in {"admin", "staff"}:
            self.action_button(toolbar, "Add animal", lambda: self.animal_dialog(load)).pack(side="right")
            self.action_button(toolbar, "Edit selected", lambda: self.edit_selected_animal(tree, load)).pack(side="right", padx=6)
        elif self.current_user["role"] == "applicant":
            self.action_button(toolbar, "Apply for selected animal",
                               lambda: self.apply_for_selected_animal(tree, load)).pack(side="right")
        if self.current_user["role"] == "admin":
            self.action_button(toolbar, "Delete selected", lambda: self.delete_selected_animal(tree, load), RED).pack(side="right", padx=6)
        tree.bind("<Double-1>", lambda e: self.view_animal(tree))
        load()

    def animal_dialog(self, refresh, existing=None):
        """Show the add/edit animal form with permanent, visible action buttons."""
        win = tk.Toplevel(self)
        win.title("Animal details")
        win.geometry("600x700")
        win.minsize(500, 560)
        win.configure(bg=WHITE)
        win.transient(self)
        win.grab_set()

        fields = {}
        specs = [
            ("Name", "name"), ("Species", "species"), ("Breed", "breed"),
            ("Age in years", "age_years"), ("Description", "description")
        ]

        tk.Label(win, text="Animal information", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 17, "bold")).pack(pady=(14, 10))

        # The form content can scroll, while the action bar remains fixed below it.
        content = tk.Frame(win, bg=WHITE)
        content.pack(fill="both", expand=True, padx=18, pady=(0, 8))
        canvas = tk.Canvas(content, bg=WHITE, highlightthickness=0)
        scrollbar = ttk.Scrollbar(content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        form = tk.Frame(canvas, bg=WHITE, padx=8)
        form_window = canvas.create_window((0, 0), window=form, anchor="nw")

        def update_scroll_region(_event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def fit_form_width(event):
            canvas.itemconfigure(form_window, width=event.width)

        form.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", fit_form_width)

        for label, key in specs:
            tk.Label(form, text=label, bg=WHITE, fg=TEXT).pack(
                anchor="w", pady=(7, 2)
            )
            if key == "description":
                widget = tk.Text(form, height=4, wrap="word")
                widget.pack(fill="x")
            else:
                widget = ttk.Entry(form)
                widget.pack(fill="x", ipady=4)
            fields[key] = widget

        tk.Label(form, text="Gender", bg=WHITE, fg=TEXT).pack(
            anchor="w", pady=(8, 2)
        )
        gender = ttk.Combobox(
            form, values=["Male", "Female", "Unknown"], state="readonly"
        )
        gender.set("Unknown")
        gender.pack(fill="x")

        tk.Label(form, text="Status", bg=WHITE, fg=TEXT).pack(
            anchor="w", pady=(8, 2)
        )
        status = ttk.Combobox(
            form, values=["Available", "Adopted", "Unavailable"], state="readonly"
        )
        status.set("Available")
        status.pack(fill="x")

        image_var = tk.StringVar()
        image_row = tk.Frame(form, bg=WHITE)
        image_row.pack(fill="x", pady=10)
        tk.Label(image_row, text="Photograph", bg=WHITE, fg=TEXT).pack(side="left")
        image_label = tk.Label(
            image_row, textvariable=image_var, bg=WHITE, fg=MUTED,
            anchor="w", justify="left", wraplength=300
        )
        image_label.pack(side="left", padx=8, fill="x", expand=True)

        def choose_image():
            path = filedialog.askopenfilename(
                parent=win,
                title="Choose an animal photograph",
                filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.webp"),
                           ("All files", "*.*")]
            )
            if path:
                image_var.set(path)

        tk.Button(image_row, text="Choose image", command=choose_image).pack(
            side="right", padx=(6, 0)
        )

        if existing:
            for key, widget in fields.items():
                value = existing.get(key, "")
                if key == "description":
                    widget.insert("1.0", value or "")
                else:
                    widget.insert(0, str(value if value is not None else ""))
            gender.set(existing.get("gender", "Unknown"))
            status.set(existing.get("status", "Available"))
            # Preserve the existing photograph unless a new one is selected.
            image_var.set(existing.get("image_path", "") or "")

        def save():
            values = {}
            for key, widget in fields.items():
                values[key] = (
                    widget.get("1.0", "end-1c").strip()
                    if key == "description" else widget.get().strip()
                )
            try:
                if existing:
                    self.animals.update_animal(
                        self.current_user, existing["animal_id"],
                        **values, gender=gender.get(), status=status.get(),
                        image_source=image_var.get() or None
                    )
                else:
                    self.animals.add_animal(
                        self.current_user, **values, gender=gender.get(),
                        image_source=image_var.get() or None
                    )
                win.destroy()
                refresh()
            except Exception as exc:
                self.handle_error(exc)

        # Fixed footer: these buttons cannot be pushed off-screen by long forms.
        footer = tk.Frame(win, bg=WHITE, padx=18, pady=12)
        footer.pack(fill="x", side="bottom")
        tk.Button(
            footer, text="Cancel", command=win.destroy,
            bg="#E9EEF5", fg=NAVY, relief="flat", padx=18, pady=10
        ).pack(side="right", padx=(8, 0))
        tk.Button(
            footer, text="Save animal", command=save,
            bg=BLUE, fg=WHITE, relief="flat", padx=22, pady=10
        ).pack(side="right")

        # Mouse-wheel scrolling on the form (Windows and Linux bindings).
        def on_mousewheel(event):
            if getattr(event, "delta", 0):
                canvas.yview_scroll(int(-event.delta / 120), "units")
            elif getattr(event, "num", None) == 4:
                canvas.yview_scroll(-1, "units")
            elif getattr(event, "num", None) == 5:
                canvas.yview_scroll(1, "units")

        canvas.bind_all("<MouseWheel>", on_mousewheel)
        canvas.bind_all("<Button-4>", on_mousewheel)
        canvas.bind_all("<Button-5>", on_mousewheel)
        win.protocol("WM_DELETE_WINDOW", lambda: (canvas.unbind_all("<MouseWheel>"),
                    canvas.unbind_all("<Button-4>"), canvas.unbind_all("<Button-5>"),
                    win.destroy()))

    def selected_id(self, tree):
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Select a record", "Please select a row first.", parent=self)
            return None
        return int(tree.item(selection[0], "values")[0])

    def edit_selected_animal(self, tree, refresh):
        animal_id = self.selected_id(tree)
        if animal_id is None:
            return
        try:
            row = self.animals.get_animal(self.current_user, animal_id)
            self.animal_dialog(refresh, row)
        except Exception as exc:
            self.handle_error(exc)

    def delete_selected_animal(self, tree, refresh):
        animal_id = self.selected_id(tree)
        if animal_id is None:
            return
        if messagebox.askyesno("Confirm deletion", "Delete this animal record?", parent=self):
            try:
                self.animals.delete_animal(self.current_user, animal_id)
                refresh()
            except Exception as exc:
                self.handle_error(exc)

    def apply_for_selected_animal(self, tree, refresh):
        animal_id = self.selected_id(tree)
        if animal_id is None:
            return
        win = tk.Toplevel(self)
        win.title("Submit adoption application")
        win.geometry("470x330")
        win.configure(bg=WHITE)
        win.transient(self)
        win.grab_set()
        tk.Label(win, text="Adoption application", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 17, "bold")).pack(pady=(20, 8))
        tk.Label(win, text="Tell the shelter why you would like to adopt this animal.",
                 bg=WHITE, fg=MUTED, wraplength=400).pack(padx=20, pady=(0, 12))
        reason = tk.Text(win, height=7, wrap="word")
        reason.pack(fill="both", expand=True, padx=24, pady=8)
        def submit():
            try:
                application_id = self.adoptions.submit_application(
                    self.current_user, animal_id, reason.get("1.0", "end").strip()
                )
                win.destroy()
                messagebox.showinfo(
                    "Application submitted",
                    f"Your application #{application_id} has been submitted.",
                    parent=self
                )
                refresh()
            except Exception as exc:
                self.handle_error(exc)
        tk.Button(win, text="Submit application", command=submit, bg=BLUE, fg=WHITE,
                  relief="flat", pady=10).pack(fill="x", padx=24, pady=15)

    def view_animal(self, tree):
        animal_id = self.selected_id(tree)
        if animal_id is None:
            return
        try:
            row = self.animals.get_animal(self.current_user, animal_id)
            messagebox.showinfo(
                row["name"],
                f"Species: {row['species']}\nBreed: {row['breed']}\nAge: {row['age_years']}\n"
                f"Gender: {row['gender']}\nStatus: {row['status']}\n\n{row['description'] or ''}",
                parent=self
            )
        except Exception as exc:
            self.handle_error(exc)

    def page_applicants(self):
        body = self.page_frame("Applicants", "Registered people interested in adopting animals.")
        toolbar = tk.Frame(body, bg=BG)
        toolbar.pack(fill="x")
        search = ttk.Entry(toolbar, width=32)
        search.pack(side="left", ipady=5)
        tree = self.make_tree(body, ("applicant_id", "full_name", "phone", "email", "address"))
        def load():
            try:
                rows = self.applicants.list_applicants(self.current_user, search.get())
                tree.delete(*tree.get_children())
                for r in rows:
                    tree.insert("", "end", values=tuple(r[k] for k in ("applicant_id", "full_name", "phone", "email", "address")))
            except Exception as exc:
                self.handle_error(exc)
        self.action_button(toolbar, "Search", load).pack(side="left", padx=6)
        load()

    def page_applications(self):
        body = self.page_frame("Applications", "Track and review adoption requests.")
        toolbar = tk.Frame(body, bg=BG)
        toolbar.pack(fill="x")
        filter_box = ttk.Combobox(toolbar, values=["All", "Pending", "Approved", "Rejected", "Withdrawn"],
                                  state="readonly", width=16)
        filter_box.set("All")
        filter_box.pack(side="left")
        tree = self.make_tree(body, ("application_id", "animal_name", "applicant_name", "status", "submitted_at"))
        def load():
            try:
                rows = self.adoptions.list_applications(
                    self.current_user, None if filter_box.get() == "All" else filter_box.get()
                )
                tree.delete(*tree.get_children())
                for r in rows:
                    tree.insert("", "end", values=(
                        r["application_id"], r["animal_name"], r["applicant_name"],
                        r["status"], r["submitted_at"]
                    ))
            except Exception as exc:
                self.handle_error(exc)
        self.action_button(toolbar, "Filter", load).pack(side="left", padx=6)
        if self.current_user["role"] in {"admin", "staff"}:
            self.action_button(toolbar, "Review selected", lambda: self.review_selected_application(tree, load)).pack(side="right")
        else:
            self.action_button(toolbar, "Withdraw selected", lambda: self.withdraw_selected_application(tree, load), RED).pack(side="right")
        load()

    def review_selected_application(self, tree, refresh):
        app_id = self.selected_id(tree)
        if app_id is None:
            return
        win = tk.Toplevel(self)
        win.title("Review adoption application")
        win.geometry("430x300")
        win.configure(bg=WHITE)
        win.transient(self)
        win.grab_set()
        tk.Label(win, text="Review application", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 16, "bold")).pack(pady=18)
        decision = ttk.Combobox(win, values=["Approved", "Rejected"], state="readonly")
        decision.set("Approved")
        decision.pack(fill="x", padx=25, pady=8)
        notes = tk.Text(win, height=5)
        notes.pack(fill="x", padx=25, pady=8)
        def save():
            try:
                self.adoptions.review_application(
                    self.current_user, app_id, decision.get(), notes.get("1.0", "end").strip()
                )
                win.destroy()
                refresh()
                messagebox.showinfo("Review saved", "Application review was saved.", parent=self)
            except Exception as exc:
                self.handle_error(exc)
        tk.Button(win, text="Save decision", command=save, bg=BLUE, fg=WHITE,
                  relief="flat", pady=9).pack(fill="x", padx=25, pady=10)

    def withdraw_selected_application(self, tree, refresh):
        app_id = self.selected_id(tree)
        if app_id is None:
            return
        if messagebox.askyesno("Withdraw application", "Withdraw this pending application?", parent=self):
            try:
                self.adoptions.withdraw_application(self.current_user, app_id)
                refresh()
            except Exception as exc:
                self.handle_error(exc)

    def page_adoptions(self):
        body = self.page_frame("Adoptions", "Completed adoption records.")
        tree = self.make_tree(body, ("adoption_id", "animal_name", "species",
                                     "applicant_name", "phone", "email", "adoption_date"))
        try:
            rows = self.adoptions.list_adoptions(self.current_user)
            for r in rows:
                tree.insert("", "end", values=tuple(r[k] for k in (
                    "adoption_id", "animal_name", "species", "applicant_name",
                    "phone", "email", "adoption_date"
                )))
        except Exception as exc:
            self.handle_error(exc)

    def page_medical(self):
        body = self.page_frame("Medical records", "Vaccinations, treatments and health checks.")
        top = tk.Frame(body, bg=BG)
        top.pack(fill="x")
        animals = self.animals.list_animals(self.current_user)
        choices = {f"{a['animal_id']} - {a['name']} ({a['species']})": a["animal_id"] for a in animals}
        selected = ttk.Combobox(top, values=list(choices), state="readonly", width=40)
        selected.pack(side="left")
        tree = self.make_tree(body, ("record_id", "record_type", "description",
                                     "record_date", "next_due_date", "veterinarian"))
        def load():
            if not selected.get():
                return
            try:
                rows = self.medical.list_records(self.current_user, choices[selected.get()])
                tree.delete(*tree.get_children())
                for r in rows:
                    tree.insert("", "end", values=tuple(r[k] for k in (
                        "record_id", "record_type", "description", "record_date",
                        "next_due_date", "veterinarian"
                    )))
            except Exception as exc:
                self.handle_error(exc)
        self.action_button(top, "Load records", load).pack(side="left", padx=6)
        def add():
            if not selected.get():
                messagebox.showwarning("Choose animal", "Select an animal first.", parent=self)
                return
            win = tk.Toplevel(self)
            win.title("Add medical record")
            win.geometry("430x460")
            win.configure(bg=WHITE)
            form = tk.Frame(win, bg=WHITE, padx=24, pady=18)
            form.pack(fill="both", expand=True)
            entries = {}
            for label, key in [("Record type", "record_type"), ("Description", "description"),
                               ("Record date (YYYY-MM-DD)", "record_date"),
                               ("Next due date (optional)", "next_due_date"),
                               ("Veterinarian", "veterinarian")]:
                tk.Label(form, text=label, bg=WHITE, fg=TEXT).pack(anchor="w", pady=(7, 2))
                entry = ttk.Entry(form)
                entry.pack(fill="x", ipady=4)
                entries[key] = entry
            entries["record_date"].insert(0, date.today().isoformat())
            def save():
                try:
                    self.medical.add_record(
                        self.current_user, choices[selected.get()],
                        **{k: v.get().strip() for k, v in entries.items()}
                    )
                    win.destroy()
                    load()
                except Exception as exc:
                    self.handle_error(exc)
            tk.Button(win, text="Save record", command=save, bg=BLUE, fg=WHITE,
                      relief="flat", pady=9).pack(fill="x", padx=24, pady=12)
        if self.current_user["role"] in {"admin", "staff"}:
            self.action_button(top, "Add record", add).pack(side="right")
        selected.bind("<<ComboboxSelected>>", lambda e: load())

    def page_users(self):
        body = self.page_frame("User accounts", "Create staff accounts and manage access.")
        toolbar = tk.Frame(body, bg=BG)
        toolbar.pack(fill="x")
        tree = self.make_tree(body, ("user_id", "username", "role", "is_active", "created_at"))
        def load():
            try:
                rows = self.auth.list_users(self.current_user)
                tree.delete(*tree.get_children())
                for r in rows:
                    tree.insert("", "end", values=tuple(r[k] for k in (
                        "user_id", "username", "role", "is_active", "created_at"
                    )))
            except Exception as exc:
                self.handle_error(exc)
        def create():
            win = tk.Toplevel(self)
            win.title("Create staff account")
            win.geometry("390x300")
            win.configure(bg=WHITE)
            form = tk.Frame(win, bg=WHITE, padx=25, pady=20)
            form.pack(fill="both", expand=True)
            entries = {}
            for label, key in [("Username", "username"), ("Password (8+ characters)", "password")]:
                tk.Label(form, text=label, bg=WHITE, fg=TEXT).pack(anchor="w", pady=(8, 2))
                entry = ttk.Entry(form, show="●" if key == "password" else "")
                entry.pack(fill="x", ipady=4)
                entries[key] = entry
            role = ttk.Combobox(form, values=["staff", "admin"], state="readonly")
            role.set("staff")
            role.pack(fill="x", pady=12)
            def save():
                try:
                    self.auth.create_staff_account(
                        self.current_user, entries["username"].get(),
                        entries["password"].get(), role.get()
                    )
                    win.destroy()
                    load()
                except Exception as exc:
                    self.handle_error(exc)
            tk.Button(form, text="Create account", command=save, bg=BLUE, fg=WHITE,
                      relief="flat", pady=8).pack(fill="x")
        def toggle():
            user_id = self.selected_id(tree)
            if user_id is None:
                return
            vals = tree.item(tree.selection()[0], "values")
            active = int(vals[3]) == 1
            try:
                self.auth.set_user_active(self.current_user, user_id, not active)
                load()
            except Exception as exc:
                self.handle_error(exc)
        self.action_button(toolbar, "Create account", create).pack(side="left")
        self.action_button(toolbar, "Activate / deactivate", toggle, ORANGE).pack(side="left", padx=8)
        load()

    def page_reports(self):
        body = self.page_frame("Reports", "Shelter activity and adoption statistics.")
        data = self.reports.dashboard_summary(self.current_user)
        grid = tk.Frame(body, bg=BG)
        grid.pack(fill="x")
        report_items = [
            ("Animals", data["total_animals"]), ("Applicants", data["total_applicants"]),
            ("Applications", data["total_applications"]), ("Adoptions", data["total_adoptions"]),
            ("Available animals", data["available_animals"]),
            ("Pending applications", data["pending_applications"])
        ]
        for i, (label, value) in enumerate(report_items):
            card = self.card(grid, label, value)
            card.grid(row=i // 3, column=i % 3, sticky="nsew", padx=6, pady=6)
            grid.columnconfigure(i % 3, weight=1)
        tk.Label(body, text="Monthly adoptions", bg=BG, fg=NAVY,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(25, 8))
        tree = self.make_tree(body, ("month", "total"), height=8)
        for row in self.reports.monthly_adoptions(self.current_user):
            tree.insert("", "end", values=(row["month"], row["total"]))


if __name__ == "__main__":
    app = PawCareApp()
    app.mainloop()
