from tkinter import *
from tkinter import messagebox, ttk #gagamitin palang para ttk.progressbar
import re
from datetime import datetime
from databasepy import *
from style import *
from dashboard import *


class LoginGUI:
    def __init__(self, root=None, db=None):
        self.root = root
        self.db = db
        self.selected_role = None
        self.login_attempts = {}
        self.reset_codes = {}
        self.role_buttons = {}
        self.saved_credentials = {"username": "", "remember": False}
        
    def show(self):
        self.clear_window()
        self.root.configure(bg=Config.COLORS["bg"])
        
        main_container = Frame(self.root, bg=Config.COLORS["bg"])
        main_container.pack(fill="both", expand=True)
        
        left_panel = Frame(main_container, bg=Config.COLORS["primary"], width=400)
        left_panel.pack(side="left", fill="both", expand=True)
        left_panel.pack_propagate(False)
        
        right_panel = Frame(main_container, bg=Config.COLORS["white"])
        right_panel.pack(side="right", fill="both", expand=True)
        
        self.create_left_panel(left_panel)
        self.create_login_right_panel(right_panel)
    
    def create_left_panel(self, parent):
        logo_frame = Frame(parent, bg=Config.COLORS["primary"])
        logo_frame.pack(expand=True)
        
        Label(
            logo_frame,
            text="🦷",
            font=("Segoe UI", 80),
            bg=Config.COLORS["primary"],
            fg="white"
        ).pack(pady=(0, 20))
        
        
        Label(
            logo_frame,
            text="Complete Dental Practice Management",
            font=("Segoe UI", 14),
            bg=Config.COLORS["primary"],
            fg=Config.COLORS["primary_light"]
        ).pack(pady=(5, 30))
        
        features = [
            ("📊", "Real-time Analytics"),
            ("📅", "Smart Appointment Scheduling"),
            ("💳", "Integrated Billing System"),
            ("📱", "Appointment and Inventory Management"),
            ("🔒", "Handling Data Better")
        ]
        
        for icon, text in features:
            feature_frame = Frame(logo_frame, bg=Config.COLORS["primary"])
            feature_frame.pack(pady=8)
            
            Label(
                feature_frame,
                text=icon,
                font=("Segoe UI", 16),
                bg=Config.COLORS["primary"],
                fg="white"
            ).pack(side="left", padx=10)
            
            Label(
                feature_frame,
                text=text,
                font=("Segoe UI", 11),
                bg=Config.COLORS["primary"],
                fg="white"
            ).pack(side="left")
        
    
    def create_login_right_panel(self, parent):
        canvas = Canvas(parent, bg=Config.COLORS["white"], highlightthickness=0)
        scrollbar = Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas, bg=Config.COLORS["white"])
    
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        welcome_frame = Frame(scrollable_frame, bg=Config.COLORS["white"])
        welcome_frame.pack(fill="x", pady=(40, 20), padx=50)
        
        Label(
            welcome_frame,
            text="Welcome!",
            font=("Segoe UI", 28, "bold"),
            bg=Config.COLORS["white"],
            fg=Config.COLORS["text"]
        ).pack(anchor="w")
        
        Label(
            welcome_frame,
            text="Please sign in to continue to your dashboard",
            font=("Segoe UI", 12),
            bg=Config.COLORS["white"],
            fg=Config.COLORS["text_light"]
        ).pack(anchor="w", pady=(5, 0))
        
        form_frame = Frame(scrollable_frame, bg=Config.COLORS["white"])
        form_frame.pack(fill="x", pady=20, padx=50)
        
        Label(
            form_frame,
            text="Select Your Role",
            font=("Segoe UI", 12, "bold"),
            bg=Config.COLORS["white"],
            fg=Config.COLORS["text"]
        ).pack(anchor="w", pady=(0, 10))
        
        role_frame = Frame(form_frame, bg=Config.COLORS["white"])
        role_frame.pack(fill="x", pady=(0, 20))
        
        self.role_var = StringVar(value="")
        
        roles = [
            ("👨‍💼 Administrator", "admin", Config.COLORS["primary"], Config.COLORS["hover_primary"]),
            ("👩‍💼 Receptionist", "receptionist", Config.COLORS["secondary"], Config.COLORS["hover_secondary"]),
            ("🦷 Dentist", "dentist", Config.COLORS["info"], Config.COLORS["hover_info"])
        ]
        
        for text, role, color, hover_color in roles:
            btn_frame = Frame(role_frame, bg=Config.COLORS["white"])
            btn_frame.pack(side="left", expand=True, fill="x", padx=5)
            
            btn = Button(
                btn_frame,
                text=text,
                font=("Segoe UI", 11),
                bg=Config.COLORS["white"],
                fg=color,
                bd=2,
                relief="flat",
                cursor="hand2",
                padx=15,
                pady=10,
                command=lambda r=role, c=color, hc=hover_color: self.on_role_selected(r, c, hc)
            )
            btn.pack(fill="x")
            
            self.role_buttons[role] = {"button": btn, "color": color, "hover_color": hover_color}
        
        self.cred_frame = Frame(form_frame, bg=Config.COLORS["white"])
        self.cred_frame.pack(fill="x", pady=20)
        
        self.create_username_field()
        self.create_password_field()
        self.create_options_frame()
        self.create_login_button()
        self.create_signup_link(form_frame)
        self.create_help_section(form_frame)
        
        self.hide_cred_fields()
    
    def create_username_field(self):
        self.username_container = Frame(self.cred_frame, bg=Config.COLORS["white"])
        
        Label(
            self.username_container,
            text="Username",
            font=("Segoe UI", 10, "bold"),
            bg=Config.COLORS["white"],
            fg=Config.COLORS["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        entry_frame = Frame(self.username_container, bg=Config.COLORS["white"], highlightthickness=1,
                              highlightcolor=Config.COLORS["primary"], highlightbackground=Config.COLORS["border"])
        entry_frame.pack(fill="x")
        
        icon_label = Label(entry_frame, text="👤", bg=Config.COLORS["white"], fg=Config.COLORS["text_light"], font=("Segoe UI", 12))
        icon_label.pack(side="left", padx=(10, 5), pady=10)
        
        self.username_entry = Entry(entry_frame, font=("Segoe UI", 11), bd=0, bg=Config.COLORS["white"], fg=Config.COLORS["text"])
        self.username_entry.pack(side="left", fill="x", expand=True, pady=10)
        
        self.clear_username_btn = Label(entry_frame, text="✖", bg=Config.COLORS["white"], fg=Config.COLORS["text_light"],
                                          cursor="hand2", font=("Segoe UI", 10))
        self.clear_username_btn.bind("<Button-1>", lambda e: self.username_entry.delete(0, END))
        
        if self.saved_credentials.get("username"):
            self.username_entry.insert(0, self.saved_credentials["username"])
    
    def create_password_field(self):
        self.password_container = Frame(self.cred_frame, bg=Config.COLORS["white"])
        
        Label(
            self.password_container,
            text="Password",
            font=("Segoe UI", 10, "bold"),
            bg=Config.COLORS["white"],
            fg=Config.COLORS["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        entry_frame = Frame(self.password_container, bg=Config.COLORS["white"], highlightthickness=1,
                              highlightcolor=Config.COLORS["primary"], highlightbackground=Config.COLORS["border"])
        entry_frame.pack(fill="x")
        
        icon_label = Label(entry_frame, text="🔒", bg=Config.COLORS["white"], fg=Config.COLORS["text_light"], font=("Segoe UI", 12))
        icon_label.pack(side="left", padx=(10, 5), pady=10)
        
        self.password_entry = Entry(
            entry_frame,
            font=("Segoe UI", 11),
            bd=0,
            bg=Config.COLORS["white"],
            fg=Config.COLORS["text"],
            show="*"
        )
        self.password_entry.pack(side="left", fill="x", expand=True, pady=10)
        
        self.toggle_password_btn = Label(
            entry_frame,
            text="👁️",
            bg=Config.COLORS["white"],
            fg=Config.COLORS["text_light"],
            cursor="hand2",
            font=("Segoe UI", 12)
        )
        self.toggle_password_btn.pack(side="right", padx=(0, 10))
        self.toggle_password_btn.bind("<Button-1>", self.toggle_password)
        
        self.password_visible = False
        
        self.strength_frame = Frame(self.password_container, bg=Config.COLORS["white"])
        self.strength_meter = Canvas(self.strength_frame, height=4, bg=Config.COLORS["border"], highlightthickness=0)
        self.strength_meter.pack(fill="x", pady=(5, 0))
        
        self.password_entry.bind('<KeyRelease>', self.update_password_strength)

    
    #dito ko ipapasok sana yung progressbar    
    def update_password_strength(self, event=None):
        password = self.password_entry.get()
        strength = 0
        
        if len(password) >= 8:
            strength += 25
        if re.search(r'[A-Z]', password):
            strength += 25
        if re.search(r'[0-9]', password):
            strength += 25
        if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            strength += 25
            
        self.strength_meter.delete("all")
        if strength > 0:
            if strength <= 25:
                color = "#DC3545"
            elif strength <= 50:
                color = "#FFC107"
            else:
                color = "#28A745"
                
            self.strength_meter.create_rectangle(0, 0, strength * 3, 4, fill=color, outline="")
    
    def create_options_frame(self):
        options_frame = Frame(self.cred_frame, bg=Config.COLORS["white"])
        options_frame.pack(fill="x", pady=(0, 15))
        
        self.remember_var = BooleanVar(value=self.saved_credentials.get("remember", False))
        remember_cb = Checkbutton(options_frame, text="Remember me", variable=self.remember_var,
                                      bg=Config.COLORS["white"], fg=Config.COLORS["text"],
                                      selectcolor=Config.COLORS["white"], activebackground=Config.COLORS["white"],
                                      font=("Segoe UI", 10))
        remember_cb.pack(side="left")
        
        self.forgot_btn = Label(options_frame, text="Forgot Password?", fg=Config.COLORS["primary"],
                                    bg=Config.COLORS["white"], cursor="hand2", font=("Segoe UI", 10, "underline"))
        self.forgot_btn.pack(side="right")
        self.forgot_btn.bind("<Button-1>", lambda e: self.forgot_password())
    
    def create_login_button(self):
        btn_container = Frame(self.cred_frame, bg=Config.COLORS["white"])
        btn_container.pack(fill="x", pady=(10, 0))
        
        self.login_btn = Styles.create_styled_button(btn_container, "Sign In", self.do_login)
        self.login_btn.pack(fill="x")
    
    def create_signup_link(self, parent):
        signup_frame = Frame(parent, bg=Config.COLORS["white"])
        signup_frame.pack(pady=20)
        
        Label(signup_frame, text="Don't have an account?", font=("Segoe UI", 10),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(side="left")
        
        signup_link = Label(signup_frame, text="Sign Up", font=("Segoe UI", 10, "bold", "underline"),
                               bg=Config.COLORS["white"], fg=Config.COLORS["primary"], cursor="hand2")
        signup_link.pack(side="left", padx=(5, 0))
        signup_link.bind("<Button-1>", lambda e: self.show_signup())
    
    def create_help_section(self, parent):
        help_frame = Frame(parent, bg=Config.COLORS["white"])
        help_frame.pack(fill="x", pady=(20, 0))
        
        separator = Frame(help_frame, bg=Config.COLORS["border"], height=1)
        separator.pack(fill="x", pady=(20, 15))
        
        links_frame = Frame(help_frame, bg=Config.COLORS["white"])
        links_frame.pack()
        
        support_links = [("📞 Need Help?", "#"), ("📧 Contact Support", "#"), ("📚 Documentation", "#")]
        
        for i, (text, _) in enumerate(support_links):
            link = Label(links_frame, text=text, fg=Config.COLORS["text_light"], bg=Config.COLORS["white"],
                           cursor="hand2", font=("Segoe UI", 9))
            link.pack(side="left", padx=10)
            if i < len(support_links) - 1:
                Label(links_frame, text="|", fg=Config.COLORS["border"], bg=Config.COLORS["white"]).pack(side="left")
    
    def hide_cred_fields(self):
        self.username_container.pack_forget()
        self.password_container.pack_forget()
    
    def show_cred_fields(self):
        self.username_container.pack(fill="x", pady=(0, 15))
        self.password_container.pack(fill="x", pady=(0, 15))
        self.username_entry.focus()
    
    def on_role_selected(self, role, color, hover_color):
        self.selected_role = role
        self.role_var.set(role)
        
        for r, btn_info in self.role_buttons.items():
            btn = btn_info["button"]
            btn.config(bg=Config.COLORS["white"])
            if r == role:
                btn.config(bg=Config.COLORS["primary_light"], fg="white")
            else:
                btn.config(fg=btn_info["color"])
        
        self.show_cred_fields()
        self.username_entry.delete(0, END)
        self.password_entry.delete(0, END)
    
    def toggle_password(self, event=None):
        if self.password_visible:
            self.password_entry.config(show="*")
            self.toggle_password_btn.config(text="👁️")
            self.password_visible = False
        else:
            self.password_entry.config(show="")
            self.toggle_password_btn.config(text="🙈")
            self.password_visible = True
    
    def do_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not self.selected_role:
            self.show_error_notification("Please select a role first")
            return
        
        if not username:
            self.show_error_notification("Please enter your username")
            return
        
        if not password:
            self.show_error_notification("Please enter your password")
            return
        
        self.login_btn.config(text="⏳ Signing in...", state="disabled")
        self.root.update()
        
        self.root.after(500, lambda: self.validate_login(username, password))
    
    def validate_login(self, username, password):
        user = self.db.authenticate_user(username, password, self.selected_role)
        
        if user:
            current_user = {
                "role": self.selected_role,
                "name": user.get("staff_name", username),
                "username": username,
                "user_id": user["user_id"]
            }
            
            self.show_success_notification(f"Welcome back, {current_user['name']}!")
            self.root.after(500, lambda: self.show_dashboard(current_user))
        else:
            self.login_btn.config(text="Sign In", state="normal")
            self.show_error_notification(f"Invalid username or password for {self.selected_role.title()}")
    
    def show_signup(self):
        self.clear_window()
        self.root.configure(bg=Config.COLORS["bg"])
        
        main_container = Frame(self.root, bg=Config.COLORS["bg"])
        main_container.pack(fill="both", expand=True)
        
        left_panel = Frame(main_container, bg=Config.COLORS["primary"], width=400)
        left_panel.pack(side="left", fill="both", expand=True)
        left_panel.pack_propagate(False)
        
        right_panel = Frame(main_container, bg=Config.COLORS["white"])
        right_panel.pack(side="right", fill="both", expand=True)
        
        self.create_left_panel(left_panel)
        self.create_signup_right_panel(right_panel)
    
    def create_signup_right_panel(self, parent):
        canvas = Canvas(parent, bg=Config.COLORS["white"], highlightthickness=0)
        scrollbar = Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas, bg=Config.COLORS["white"])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        header_frame = Frame(scrollable_frame, bg=Config.COLORS["white"])
        header_frame.pack(fill="x", pady=(40, 20), padx=50)
        
        Label(header_frame, text="Create Account", font=("Segoe UI", 28, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(anchor="w")
        
        Label(header_frame, text="Join DentalClinic Pro and start managing your practice",
                font=("Segoe UI", 12), bg=Config.COLORS["white"], fg=Config.COLORS["text_light"]).pack(anchor="w", pady=(5, 0))
        
        form_frame = Frame(scrollable_frame, bg=Config.COLORS["white"])
        form_frame.pack(fill="x", pady=20, padx=50)
        
        Label(form_frame, text="Select Your Role", font=("Segoe UI", 12, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(anchor="w", pady=(0, 10))
        
        role_frame = Frame(form_frame, bg=Config.COLORS["white"])
        role_frame.pack(fill="x", pady=(0, 20))
        
        self.signup_role_var = StringVar(value="")
        self.signup_role_buttons = []
        
        signup_roles = [
            ("👨‍💼 Administrator", "admin", Config.COLORS["primary"]),
            ("👩‍💼 Receptionist", "receptionist", Config.COLORS["secondary"]),
            ("🦷 Dentist", "dentist", Config.COLORS["info"])
        ]
        
        for text, role, color in signup_roles:
            btn = Button(role_frame, text=text, font=("Segoe UI", 11), bg=Config.COLORS["white"],
                           fg=color, bd=2, relief="flat", cursor="hand2", padx=15, pady=10,
                           command=lambda r=role, c=color: self.select_signup_role(r, c))
            btn.pack(side="left", expand=True, fill="x", padx=5)
            self.signup_role_buttons.append({"button": btn, "role": role, "color": color})
        
        self.signup_frame = Frame(form_frame, bg=Config.COLORS["white"])
        self.signup_frame.pack(fill="x", pady=20)
        
        fields = [
            ("Full Name", "signup_name_entry"),
            ("Username", "signup_username_entry"),
            ("Email Address", "signup_email_entry"),
            ("Phone Number", "signup_phone_entry"),
            ("Password", "signup_password_entry", "*"),
            ("Confirm Password", "signup_confirm_entry", "*")
        ]
        
        for field in fields:
            Label(self.signup_frame, text=field[0], font=("Segoe UI", 10, "bold"),
                    bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(anchor="w", pady=(0, 5))
            
            show = field[2] if len(field) > 2 else None
            entry = Entry(self.signup_frame, font=("Segoe UI", 11), bd=1, relief="solid",
                            highlightthickness=1, highlightcolor=Config.COLORS["primary"], show=show)
            entry.pack(fill="x", pady=(0, 15))
            setattr(self, field[1], entry)
        
        self.terms_var = BooleanVar()
        terms_frame = Frame(self.signup_frame, bg=Config.COLORS["white"])
        terms_frame.pack(fill="x", pady=10)
        
        Checkbutton(terms_frame, variable=self.terms_var, bg=Config.COLORS["white"],
                      selectcolor=Config.COLORS["white"]).pack(side="left")
        Label(terms_frame, text="I agree to the Terms and Conditions", font=("Segoe UI", 10),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(side="left", padx=(5, 0))
        
        signup_btn = Styles.create_styled_button(self.signup_frame, "Create Account", self.do_signup)
        signup_btn.pack(fill="x", pady=(20, 10))
        
        login_link_frame = Frame(self.signup_frame, bg=Config.COLORS["white"])
        login_link_frame.pack(pady=10)
        
        Label(login_link_frame, text="Already have an account?", font=("Segoe UI", 10),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(side="left")
        
        login_link = Label(login_link_frame, text="Sign In", font=("Segoe UI", 10, "bold", "underline"),
                             bg=Config.COLORS["white"], fg=Config.COLORS["primary"], cursor="hand2")
        login_link.pack(side="left", padx=(5, 0))
        login_link.bind("<Button-1>", lambda e: self.show())
        
        self.hide_signup_fields()
    
    def select_signup_role(self, role, color):
        self.selected_signup_role = role
        
        for btn_info in self.signup_role_buttons:
            btn = btn_info["button"]
            if btn_info["role"] == role:
                btn.config(bg=color, fg="white")
            else:
                btn.config(bg=Config.COLORS["white"], fg=btn_info["color"])
        
        self.show_signup_fields()
    
    def hide_signup_fields(self):
        for widget in self.signup_frame.winfo_children():
            widget.pack_forget()
    
    def show_signup_fields(self):
        for widget in self.signup_frame.winfo_children():
            widget.pack(fill="x", pady=(0, 15))
    
    def do_signup(self):
        if not hasattr(self, 'selected_signup_role') or not self.selected_signup_role:
            self.show_error_notification("Please select a role first")
            return
        
        name = self.signup_name_entry.get().strip()
        username = self.signup_username_entry.get().strip()
        password = self.signup_password_entry.get()
        confirm = self.signup_confirm_entry.get()
        email = self.signup_email_entry.get().strip()
        
        if not all([name, username, password]):
            self.show_error_notification("Please fill in all required fields")
            return
        
        if password != confirm:
            self.show_error_notification("Passwords do not match")
            return
        
        if len(password) < 8:
            self.show_error_notification("Password must be at least 8 characters")
            return
        
        if not self.terms_var.get():
            self.show_error_notification("Please agree to the Terms and Conditions")
            return
        
        if self.db.check_username_exists(username):
            self.show_error_notification("Username already exists")
            return
        
        user_id = self.db.create_user(username, password, self.selected_signup_role, email , name)
        
        if user_id:
            self.show_success_notification(f"Account created successfully! Welcome, {name}!")
            self.root.after(1500, self.show)
        else:
            self.show_error_notification("Failed to create account. Please try again.")
    
    def forgot_password(self):
        messagebox.showinfo("Password Reset", "Please contact your system administrator to reset your password.")
    
    def show_error_notification(self, message):
        toast = Toplevel(self.root)
        toast.title("")
        toast.configure(bg=Config.COLORS["danger"])
        toast.overrideredirect(True)
        
        x = self.root.winfo_rootx() + self.root.winfo_width() - 350
        y = self.root.winfo_rooty() + 20
        toast.geometry(f"330x60+{x}+{y}")
        
        Label(toast, text="❌ Error", font=("Segoe UI", 10, "bold"),
                bg=Config.COLORS["danger"], fg="white").pack(anchor="w", padx=10, pady=(5, 0))
        Label(toast, text=message, font=("Segoe UI", 9),
                bg=Config.COLORS["danger"], fg="white", wraplength=300).pack(anchor="w", padx=10, pady=(0, 5))
        
        toast.after(3000, toast.destroy)
    
    def show_success_notification(self, message):
        toast = Toplevel(self.root)
        toast.title("")
        toast.configure(bg=Config.COLORS["success"])
        toast.overrideredirect(True)
        
        x = self.root.winfo_rootx() + self.root.winfo_width() - 350
        y = self.root.winfo_rooty() + 20
        toast.geometry(f"330x60+{x}+{y}")
        
        Label(toast, text="✓ Success", font=("Segoe UI", 10, "bold"),
                bg=Config.COLORS["success"], fg="white").pack(anchor="w", padx=10, pady=(5, 0))
        Label(toast, text=message, font=("Segoe UI", 9),
                bg=Config.COLORS["success"], fg="white", wraplength=300).pack(anchor="w", padx=10, pady=(0, 5))
        
        toast.after(2000, toast.destroy)
    
    def show_dashboard(self, current_user):
        dashboard = DashboardGUI(self.root, self.db, current_user)
        dashboard.show()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()