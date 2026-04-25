import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import random
import re
from datetime import datetime
import hashlib
import mysql.connector
from mysql.connector import Error

class EnhancedLoginGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("DentalClinic Pro - Login")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)
        
        self.colors = {
            "bg": "#F0F4F8",
            "white": "#FFFFFF",
            "primary": "#2C5F8A",
            "primary_dark": "#1E405E",
            "primary_light": "#4A8BB7",
            "secondary": "#00A896",
            "secondary_dark": "#028070",
            "danger": "#DC3545",
            "warning": "#FFC107",
            "info": "#17A2B8",
            "text": "#2D3748",
            "text_light": "#718096",
            "dark": "#1A202C",
            "border": "#E2E8F0",
            "success": "#28A745",
            "shadow": "#00000020",
            "hover_primary": "#3A6F9A",
            "hover_secondary": "#1AB89E",
            "hover_info": "#2EB5D0"
        }
        
        self.selected_role = None
        self.reset_codes = {}
        self.login_attempts = {}
        self.current_user = None
        self.role_buttons = {}
        self.db_connection = None
        
        self.connect_to_database()
        self.load_saved_credentials()
        
    def connect_to_database(self):
        try:
            self.db_connection = mysql.connector.connect(
                host='localhost',
                database='dental_clinic_db',
                user='root',
                password=''
            )
            if self.db_connection.is_connected():
                print("Successfully connected to database")
        except Error as e:
            print(f"Error connecting to database: {e}")
            messagebox.showerror("Database Error", 
                               "Could not connect to the database. Please ensure MySQL is running.")
            
    def execute_query(self, query, params=None):
        cursor = None
        try:
            cursor = self.db_connection.cursor(dictionary=True)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if query.strip().upper().startswith('SELECT'):
                result = cursor.fetchall()
                return result
            else:
                self.db_connection.commit()
                return cursor.lastrowid
        except Error as e:
            print(f"Query error: {e}")
            if self.db_connection:
                self.db_connection.rollback()
            return None
        finally:
            if cursor:
                cursor.close()
                
    def load_saved_credentials(self):
        self.saved_credentials = {
            "username": "",
            "remember": False
        }
        
    def show_login(self):
        self.clear_window()
        self.root.configure(bg=self.colors["bg"])
        
        main_container = tk.Frame(self.root, bg=self.colors["bg"])
        main_container.pack(fill="both", expand=True)
        
        left_panel = tk.Frame(main_container, bg=self.colors["primary"], width=400)
        left_panel.pack(side="left", fill="both", expand=True)
        left_panel.pack_propagate(False)
        
        right_panel = tk.Frame(main_container, bg=self.colors["white"])
        right_panel.pack(side="right", fill="both", expand=True)
        
        self.create_left_panel(left_panel)
        self.create_right_panel(right_panel, show_signup=False)
        
    def show_signup(self):
        self.clear_window()
        self.root.configure(bg=self.colors["bg"])
        
        main_container = tk.Frame(self.root, bg=self.colors["bg"])
        main_container.pack(fill="both", expand=True)
        
        left_panel = tk.Frame(main_container, bg=self.colors["primary"], width=400)
        left_panel.pack(side="left", fill="both", expand=True)
        left_panel.pack_propagate(False)
        
        right_panel = tk.Frame(main_container, bg=self.colors["white"])
        right_panel.pack(side="right", fill="both", expand=True)
        
        self.create_left_panel(left_panel)
        self.create_right_panel(right_panel, show_signup=True)
        
    def create_left_panel(self, parent):
        logo_frame = tk.Frame(parent, bg=self.colors["primary"])
        logo_frame.pack(expand=True)
        
        self.dental_icon = tk.Label(
            logo_frame,
            text="🦷",
            font=("Segoe UI", 80),
            bg=self.colors["primary"],
            fg="white"
        )
        self.dental_icon.pack(pady=(0, 20))
        
        tk.Label(
            logo_frame,
            text="DentalClinic Pro",
            font=("Segoe UI", 32, "bold"),
            bg=self.colors["primary"],
            fg="white"
        ).pack()
        
        tk.Label(
            logo_frame,
            text="Complete Dental Practice Management",
            font=("Segoe UI", 14),
            bg=self.colors["primary"],
            fg=self.colors["primary_light"]
        ).pack(pady=(5, 30))
        
        features = [
            ("📊", "Real-time Analytics"),
            ("📅", "Smart Appointment Scheduling"),
            ("💳", "Integrated Billing System"),
            ("📱", "Patient Portal Access"),
            ("🔒", "HIPAA Compliant Security")
        ]
        
        for icon, text in features:
            feature_frame = tk.Frame(logo_frame, bg=self.colors["primary"])
            feature_frame.pack(pady=8)
            
            tk.Label(
                feature_frame,
                text=icon,
                font=("Segoe UI", 16),
                bg=self.colors["primary"],
                fg="white"
            ).pack(side="left", padx=10)
            
            tk.Label(
                feature_frame,
                text=text,
                font=("Segoe UI", 11),
                bg=self.colors["primary"],
                fg="white"
            ).pack(side="left")
        
        tk.Label(
            parent,
            text="Version 3.0.0 | © 2024 DentalClinic Pro",
            font=("Segoe UI", 9),
            bg=self.colors["primary"],
            fg=self.colors["primary_light"]
        ).pack(side="bottom", pady=20)
        
    def create_right_panel(self, parent, show_signup=False):
        canvas = tk.Canvas(parent, bg=self.colors["white"], highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors["white"])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        if not show_signup:
            self.create_login_form(scrollable_frame)
        else:
            self.create_signup_form(scrollable_frame)
            
    def create_login_form(self, parent):
        welcome_frame = tk.Frame(parent, bg=self.colors["white"])
        welcome_frame.pack(fill="x", pady=(40, 20), padx=50)
        
        tk.Label(
            welcome_frame,
            text="Welcome Back",
            font=("Segoe UI", 28, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w")
        
        tk.Label(
            welcome_frame,
            text="Please sign in to continue to your dashboard",
            font=("Segoe UI", 12),
            bg=self.colors["white"],
            fg=self.colors["text_light"]
        ).pack(anchor="w", pady=(5, 0))
        
        form_frame = tk.Frame(parent, bg=self.colors["white"])
        form_frame.pack(fill="x", pady=20, padx=50)
        
        tk.Label(
            form_frame,
            text="Select Your Role",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 10))
        
        role_frame = tk.Frame(form_frame, bg=self.colors["white"])
        role_frame.pack(fill="x", pady=(0, 20))
        
        self.role_var = tk.StringVar(value="")
        
        roles = [
            ("👨‍💼 Administrator", "admin", self.colors["primary"], self.colors["hover_primary"]),
            ("👩‍💼 Receptionist", "receptionist", self.colors["secondary"], self.colors["hover_secondary"]),
            ("🦷 Dentist", "dentist", self.colors["info"], self.colors["hover_info"])
        ]
        
        for text, role, color, hover_color in roles:
            btn_frame = tk.Frame(role_frame, bg=self.colors["white"])
            btn_frame.pack(side="left", expand=True, fill="x", padx=5)
            
            btn = tk.Button(
                btn_frame,
                text=text,
                font=("Segoe UI", 11),
                bg=self.colors["white"],
                fg=color,
                bd=2,
                relief="flat",
                cursor="hand2",
                padx=15,
                pady=10,
                command=lambda r=role, c=color, hc=hover_color: self.on_role_selected(r, c, hc)
            )
            btn.pack(fill="x")
            
            self.role_buttons[role] = {
                "button": btn,
                "color": color,
                "hover_color": hover_color
            }
        
        self.cred_frame = tk.Frame(form_frame, bg=self.colors["white"])
        self.cred_frame.pack(fill="x", pady=20)
        
        self.create_username_field()
        self.create_password_field()
        self.create_options_frame()
        self.create_login_button()
        self.create_signup_link(form_frame)
        self.create_help_section(form_frame)
        
        self.hide_cred_fields()
        
    def create_signup_form(self, parent):
        header_frame = tk.Frame(parent, bg=self.colors["white"])
        header_frame.pack(fill="x", pady=(40, 20), padx=50)
        
        tk.Label(
            header_frame,
            text="Create Account",
            font=("Segoe UI", 28, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w")
        
        tk.Label(
            header_frame,
            text="Join DentalClinic Pro and start managing your practice",
            font=("Segoe UI", 12),
            bg=self.colors["white"],
            fg=self.colors["text_light"]
        ).pack(anchor="w", pady=(5, 0))
        
        form_frame = tk.Frame(parent, bg=self.colors["white"])
        form_frame.pack(fill="x", pady=20, padx=50)
        
        tk.Label(
            form_frame,
            text="Select Your Role",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 10))
        
        role_frame = tk.Frame(form_frame, bg=self.colors["white"])
        role_frame.pack(fill="x", pady=(0, 20))
        
        self.signup_role_var = tk.StringVar(value="")
        
        signup_roles = [
            ("👨‍💼 Administrator", "admin", self.colors["primary"]),
            ("👩‍💼 Receptionist", "receptionist", self.colors["secondary"]),
            ("🦷 Dentist", "dentist", self.colors["info"])
        ]
        
        self.signup_role_buttons = []
        for text, role, color in signup_roles:
            btn = tk.Button(
                role_frame,
                text=text,
                font=("Segoe UI", 11),
                bg=self.colors["white"],
                fg=color,
                bd=2,
                relief="flat",
                cursor="hand2",
                padx=15,
                pady=10,
                command=lambda r=role, c=color: self.select_signup_role(r, c)
            )
            btn.pack(side="left", expand=True, fill="x", padx=5)
            self.signup_role_buttons.append({"button": btn, "role": role, "color": color})
            
        self.signup_frame = tk.Frame(form_frame, bg=self.colors["white"])
        self.signup_frame.pack(fill="x", pady=20)
        
        tk.Label(
            self.signup_frame,
            text="Full Name",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        self.signup_name_entry = tk.Entry(
            self.signup_frame,
            font=("Segoe UI", 11),
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightcolor=self.colors["primary"]
        )
        self.signup_name_entry.pack(fill="x", pady=(0, 15))
        
        tk.Label(
            self.signup_frame,
            text="Username",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        self.signup_username_entry = tk.Entry(
            self.signup_frame,
            font=("Segoe UI", 11),
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightcolor=self.colors["primary"]
        )
        self.signup_username_entry.pack(fill="x", pady=(0, 15))
        
        tk.Label(
            self.signup_frame,
            text="Email Address",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        self.signup_email_entry = tk.Entry(
            self.signup_frame,
            font=("Segoe UI", 11),
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightcolor=self.colors["primary"]
        )
        self.signup_email_entry.pack(fill="x", pady=(0, 15))
        
        tk.Label(
            self.signup_frame,
            text="Phone Number",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        self.signup_phone_entry = tk.Entry(
            self.signup_frame,
            font=("Segoe UI", 11),
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightcolor=self.colors["primary"]
        )
        self.signup_phone_entry.pack(fill="x", pady=(0, 15))
        
        tk.Label(
            self.signup_frame,
            text="Password",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        self.signup_password_entry = tk.Entry(
            self.signup_frame,
            font=("Segoe UI", 11),
            show="*",
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightcolor=self.colors["primary"]
        )
        self.signup_password_entry.pack(fill="x", pady=(0, 15))
        self.signup_password_entry.bind('<KeyRelease>', self.check_signup_password_strength)
        
        self.signup_strength_frame = tk.Frame(self.signup_frame, bg=self.colors["white"])
        self.signup_strength_meter = tk.Canvas(self.signup_strength_frame, height=4, bg=self.colors["border"], highlightthickness=0)
        self.signup_strength_meter.pack(fill="x", pady=(5, 10))
        
        tk.Label(
            self.signup_frame,
            text="Confirm Password",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        self.signup_confirm_entry = tk.Entry(
            self.signup_frame,
            font=("Segoe UI", 11),
            show="*",
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightcolor=self.colors["primary"]
        )
        self.signup_confirm_entry.pack(fill="x", pady=(0, 15))
        
        self.terms_var = tk.BooleanVar()
        terms_frame = tk.Frame(self.signup_frame, bg=self.colors["white"])
        terms_frame.pack(fill="x", pady=10)
        
        tk.Checkbutton(
            terms_frame,
            variable=self.terms_var,
            bg=self.colors["white"],
            selectcolor=self.colors["white"]
        ).pack(side="left")
        
        tk.Label(
            terms_frame,
            text="I agree to the Terms and Conditions",
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(side="left", padx=(5, 0))
        
        signup_btn = tk.Button(
            self.signup_frame,
            text="Create Account",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors["primary"],
            fg="white",
            bd=0,
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=12,
            command=self.do_signup
        )
        signup_btn.pack(fill="x", pady=(20, 10))
        
        login_link_frame = tk.Frame(self.signup_frame, bg=self.colors["white"])
        login_link_frame.pack(pady=10)
        
        tk.Label(
            login_link_frame,
            text="Already have an account?",
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(side="left")
        
        login_link = tk.Label(
            login_link_frame,
            text="Sign In",
            font=("Segoe UI", 10, "bold", "underline"),
            bg=self.colors["white"],
            fg=self.colors["primary"],
            cursor="hand2"
        )
        login_link.pack(side="left", padx=(5, 0))
        login_link.bind("<Button-1>", lambda e: self.show_login())
        
        self.hide_signup_fields()
        
    def select_signup_role(self, role, color):
        self.selected_signup_role = role
        
        for btn_info in self.signup_role_buttons:
            btn = btn_info["button"]
            if btn_info["role"] == role:
                btn.config(bg=color, fg="white")
            else:
                btn.config(bg=self.colors["white"], fg=btn_info["color"])
                
        self.show_signup_fields()
        
    def hide_signup_fields(self):
        for widget in self.signup_frame.winfo_children():
            if widget not in [self.signup_frame.winfo_children()[0]]:
                widget.pack_forget()
                
    def show_signup_fields(self):
        for widget in self.signup_frame.winfo_children():
            widget.pack(fill="x", pady=(0, 15) if widget != self.signup_frame.winfo_children()[-1] else (0, 0))
            
    def check_signup_password_strength(self, event=None):
        password = self.signup_password_entry.get()
        strength = 0
        
        if len(password) >= 8:
            strength += 25
        if re.search(r'[A-Z]', password):
            strength += 25
        if re.search(r'[0-9]', password):
            strength += 25
        if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            strength += 25
            
        self.signup_strength_meter.delete("all")
        if strength > 0:
            if strength <= 25:
                color = "#DC3545"
            elif strength <= 50:
                color = "#FFC107"
            else:
                color = "#28A745"
                
            self.signup_strength_meter.create_rectangle(0, 0, strength * 3, 4, fill=color, outline="")
            
    def do_signup(self):
        if not hasattr(self, 'selected_signup_role') or not self.selected_signup_role:
            self.show_error_notification("Please select a role first")
            return
            
        name = self.signup_name_entry.get().strip()
        username = self.signup_username_entry.get().strip()
        email = self.signup_email_entry.get().strip()
        phone = self.signup_phone_entry.get().strip()
        password = self.signup_password_entry.get()
        confirm_password = self.signup_confirm_entry.get()
        
        if not all([name, username, email, phone, password]):
            self.show_error_notification("Please fill in all fields")
            return
            
        if password != confirm_password:
            self.show_error_notification("Passwords do not match")
            return
            
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            self.show_error_notification("Please enter a valid email address")
            return
            
        if len(password) < 8:
            self.show_error_notification("Password must be at least 8 characters long")
            return
            
        if not self.terms_var.get():
            self.show_error_notification("Please agree to the Terms and Conditions")
            return
            
        check_query = "SELECT user_id FROM users WHERE username = %s"
        existing_user = self.execute_query(check_query, (username,))
        
        if existing_user:
            self.show_error_notification("Username already exists")
            return
            
        hashed_password = self.hash_password(password)
        
        insert_user_query = """
            INSERT INTO users (username, password, role)
            VALUES (%s, %s, %s)
        """
        user_id = self.execute_query(insert_user_query, (username, hashed_password, self.selected_signup_role))
        
        if user_id:
            insert_staff_query = """
                INSERT INTO staff (user_id, staff_name, role)
                VALUES (%s, %s, %s)
            """
            self.execute_query(insert_staff_query, (user_id, name, self.selected_signup_role))
            
            self.show_success_notification(f"Account created successfully! Welcome, {name}!")
            self.root.after(1500, self.show_login)
        else:
            self.show_error_notification("Failed to create account. Please try again.")
            
    def create_username_field(self):
        self.username_container = tk.Frame(self.cred_frame, bg=self.colors["white"])
        
        tk.Label(
            self.username_container,
            text="Username",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        entry_frame = tk.Frame(self.username_container, bg=self.colors["white"], highlightthickness=1, 
                              highlightcolor=self.colors["primary"], highlightbackground=self.colors["border"])
        entry_frame.pack(fill="x")
        
        icon_label = tk.Label(entry_frame, text="👤", bg=self.colors["white"], fg=self.colors["text_light"], font=("Segoe UI", 12))
        icon_label.pack(side="left", padx=(10, 5), pady=10)
        
        self.username_entry = tk.Entry(
            entry_frame,
            font=("Segoe UI", 11),
            bd=0,
            bg=self.colors["white"],
            fg=self.colors["text"]
        )
        self.username_entry.pack(side="left", fill="x", expand=True, pady=10)
        
        self.clear_username_btn = tk.Label(
            entry_frame,
            text="✖",
            bg=self.colors["white"],
            fg=self.colors["text_light"],
            cursor="hand2",
            font=("Segoe UI", 10)
        )
        self.clear_username_btn.bind("<Button-1>", lambda e: self.username_entry.delete(0, tk.END))
        
        if self.saved_credentials.get("username"):
            self.username_entry.insert(0, self.saved_credentials["username"])
            
    def create_password_field(self):
        self.password_container = tk.Frame(self.cred_frame, bg=self.colors["white"])
        
        tk.Label(
            self.password_container,
            text="Password",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        entry_frame = tk.Frame(self.password_container, bg=self.colors["white"], highlightthickness=1,
                              highlightcolor=self.colors["primary"], highlightbackground=self.colors["border"])
        entry_frame.pack(fill="x")
        
        icon_label = tk.Label(entry_frame, text="🔒", bg=self.colors["white"], fg=self.colors["text_light"], font=("Segoe UI", 12))
        icon_label.pack(side="left", padx=(10, 5), pady=10)
        
        self.password_entry = tk.Entry(
            entry_frame,
            font=("Segoe UI", 11),
            bd=0,
            bg=self.colors["white"],
            fg=self.colors["text"],
            show="*"
        )
        self.password_entry.pack(side="left", fill="x", expand=True, pady=10)
        
        self.toggle_password_btn = tk.Label(
            entry_frame,
            text="👁️",
            bg=self.colors["white"],
            fg=self.colors["text_light"],
            cursor="hand2",
            font=("Segoe UI", 12)
        )
        self.toggle_password_btn.pack(side="right", padx=(0, 10))
        self.toggle_password_btn.bind("<Button-1>", self.toggle_password)
        
        self.password_visible = False
        
        self.strength_frame = tk.Frame(self.password_container, bg=self.colors["white"])
        self.strength_meter = tk.Canvas(self.strength_frame, height=4, bg=self.colors["border"], highlightthickness=0)
        self.strength_meter.pack(fill="x", pady=(5, 0))
        
        self.password_entry.bind('<KeyRelease>', self.update_password_strength)
        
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
        options_frame = tk.Frame(self.cred_frame, bg=self.colors["white"])
        options_frame.pack(fill="x", pady=(0, 15))
        
        self.remember_var = tk.BooleanVar(value=self.saved_credentials.get("remember", False))
        remember_cb = tk.Checkbutton(
            options_frame,
            text="Remember me",
            variable=self.remember_var,
            bg=self.colors["white"],
            fg=self.colors["text"],
            selectcolor=self.colors["white"],
            activebackground=self.colors["white"],
            font=("Segoe UI", 10)
        )
        remember_cb.pack(side="left")
        
        self.forgot_btn = tk.Label(
            options_frame,
            text="Forgot Password?",
            fg=self.colors["primary"],
            bg=self.colors["white"],
            cursor="hand2",
            font=("Segoe UI", 10, "underline")
        )
        self.forgot_btn.pack(side="right")
        self.forgot_btn.bind("<Button-1>", lambda e: self.forgot_password())
        
    def create_login_button(self):
        btn_container = tk.Frame(self.cred_frame, bg=self.colors["white"])
        btn_container.pack(fill="x", pady=(10, 0))
        
        self.login_btn = tk.Button(
            btn_container,
            text="Sign In",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors["primary"],
            fg="white",
            bd=0,
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=12,
            command=self.do_login
        )
        self.login_btn.pack(fill="x")
        
        def on_enter(e):
            if self.login_btn.cget("state") != "disabled":
                self.login_btn.config(bg=self.colors["primary_dark"])
                
        def on_leave(e):
            if self.login_btn.cget("state") != "disabled":
                self.login_btn.config(bg=self.colors["primary"])
                
        self.login_btn.bind("<Enter>", on_enter)
        self.login_btn.bind("<Leave>", on_leave)
        
    def create_signup_link(self, parent):
        signup_frame = tk.Frame(parent, bg=self.colors["white"])
        signup_frame.pack(pady=20)
        
        tk.Label(
            signup_frame,
            text="Don't have an account?",
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(side="left")
        
        signup_link = tk.Label(
            signup_frame,
            text="Sign Up",
            font=("Segoe UI", 10, "bold", "underline"),
            bg=self.colors["white"],
            fg=self.colors["primary"],
            cursor="hand2"
        )
        signup_link.pack(side="left", padx=(5, 0))
        signup_link.bind("<Button-1>", lambda e: self.show_signup())
        
    def create_help_section(self, parent):
        help_frame = tk.Frame(parent, bg=self.colors["white"])
        help_frame.pack(fill="x", pady=(20, 0))
        
        separator = tk.Frame(help_frame, bg=self.colors["border"], height=1)
        separator.pack(fill="x", pady=(20, 15))
        
        links_frame = tk.Frame(help_frame, bg=self.colors["white"])
        links_frame.pack()
        
        support_links = [
            ("📞 Need Help?", "#"),
            ("📧 Contact Support", "#"),
            ("📚 Documentation", "#")
        ]
        
        for i, (text, _) in enumerate(support_links):
            link = tk.Label(
                links_frame,
                text=text,
                fg=self.colors["text_light"],
                bg=self.colors["white"],
                cursor="hand2",
                font=("Segoe UI", 9)
            )
            link.pack(side="left", padx=10)
            if i < len(support_links) - 1:
                tk.Label(links_frame, text="|", fg=self.colors["border"], bg=self.colors["white"]).pack(side="left")
                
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
            btn.config(bg=self.colors["white"])
            if r == role:
                btn.config(bg=self.colors["primary_light"], fg="white")
                
                def on_enter_selected(e, b=btn, hc=hover_color):
                    b.config(bg=hc)
                    
                def on_leave_selected(e, b=btn, c=self.colors["primary_light"]):
                    b.config(bg=c)
                    
                btn.unbind("<Enter>")
                btn.unbind("<Leave>")
                btn.bind("<Enter>", on_enter_selected)
                btn.bind("<Leave>", on_leave_selected)
            else:
                btn.unbind("<Enter>")
                btn.unbind("<Leave>")
                
                def on_enter_normal(e, b=btn, c=btn_info["color"], hc=btn_info["hover_color"]):
                    b.config(bg=hc, fg="white")
                    
                def on_leave_normal(e, b=btn, c=btn_info["color"]):
                    b.config(bg=self.colors["white"], fg=c)
                    
                btn.bind("<Enter>", on_enter_normal)
                btn.bind("<Leave>", on_leave_normal)
                
        self.show_cred_fields()
        
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.password_entry.config(show="*")
        self.password_visible = False
        self.toggle_password_btn.config(text="👁️")
        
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
            self.username_entry.focus()
            return
            
        if not password:
            self.show_error_notification("Please enter your password")
            self.password_entry.focus()
            return
            
        ip_key = f"{self.selected_role}_{username}"
        if ip_key in self.login_attempts and self.login_attempts[ip_key] >= 5:
            messagebox.showerror("Account Locked", "Too many failed attempts. Please try again after 15 minutes.")
            return
            
        self.login_btn.config(text="⏳ Signing in...", state="disabled")
        self.root.update()
        
        self.root.after(800, lambda: self.validate_login(username, password, ip_key))
        
    def validate_login(self, username, password, ip_key):
        hashed_password = self.hash_password(password)
        
        query = """
            SELECT u.user_id, u.username, u.role, s.staff_name
            FROM users u
            LEFT JOIN staff s ON u.user_id = s.user_id
            WHERE u.username = %s AND u.password = %s AND u.role = %s
        """
        
        result = self.execute_query(query, (username, hashed_password, self.selected_role))
        
        if result:
            user_data = result[0]
            
            if ip_key in self.login_attempts:
                del self.login_attempts[ip_key]
                
            self.current_user = {
                "role": self.selected_role,
                "name": user_data.get("staff_name", username),
                "username": username,
                "user_id": user_data["user_id"]
            }
            
            if self.remember_var.get():
                self.save_credentials(username)
                
            self.show_success_notification(f"Welcome back, {self.current_user['name']}!")
            self.root.after(500, self.show_dashboard)
        else:
            self.login_attempts[ip_key] = self.login_attempts.get(ip_key, 0) + 1
            remaining = 5 - self.login_attempts[ip_key]
            
            self.login_btn.config(text="Sign In", state="normal")
            self.show_error_notification(
                f"Invalid username or password for {self.selected_role.title()}\n"
                f"{remaining} attempts remaining"
            )
            
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
        
    def save_credentials(self, username):
        self.saved_credentials = {
            "username": username,
            "remember": True
        }
        
    def show_error_notification(self, message):
        toast = tk.Toplevel(self.root)
        toast.title("")
        toast.configure(bg=self.colors["danger"])
        toast.overrideredirect(True)
        
        x = self.root.winfo_rootx() + self.root.winfo_width() - 350
        y = self.root.winfo_rooty() + 20
        toast.geometry(f"330x60+{x}+{y}")
        
        tk.Label(
            toast,
            text="❌ Error",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["danger"],
            fg="white"
        ).pack(anchor="w", padx=10, pady=(5, 0))
        
        tk.Label(
            toast,
            text=message,
            font=("Segoe UI", 9),
            bg=self.colors["danger"],
            fg="white",
            wraplength=300
        ).pack(anchor="w", padx=10, pady=(0, 5))
        
        toast.after(3000, toast.destroy)
        
    def show_success_notification(self, message):
        toast = tk.Toplevel(self.root)
        toast.title("")
        toast.configure(bg=self.colors["success"])
        toast.overrideredirect(True)
        
        x = self.root.winfo_rootx() + self.root.winfo_width() - 350
        y = self.root.winfo_rooty() + 20
        toast.geometry(f"330x60+{x}+{y}")
        
        tk.Label(
            toast,
            text="✓ Success",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["success"],
            fg="white"
        ).pack(anchor="w", padx=10, pady=(5, 0))
        
        tk.Label(
            toast,
            text=message,
            font=("Segoe UI", 9),
            bg=self.colors["success"],
            fg="white",
            wraplength=300
        ).pack(anchor="w", padx=10, pady=(0, 5))
        
        toast.after(2000, toast.destroy)
        
    def forgot_password(self):
        if not self.selected_role:
            self.show_error_notification("Please select a role first")
            return
            
        dialog = tk.Toplevel(self.root)
        dialog.title("Reset Password")
        dialog.geometry("450x350")
        dialog.configure(bg=self.colors["white"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + self.root.winfo_width()//2 - 225,
            self.root.winfo_rooty() + self.root.winfo_height()//2 - 175
        ))
        
        header = tk.Frame(dialog, bg=self.colors["primary"], height=80)
        header.pack(fill="x")
        
        tk.Label(
            header,
            text="🔐 Password Reset",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors["primary"],
            fg="white"
        ).pack(pady=25)
        
        content = tk.Frame(dialog, bg=self.colors["white"])
        content.pack(fill="both", expand=True, padx=30, pady=30)
        
        tk.Label(
            content,
            text=f"Reset password for {self.selected_role.title()} account",
            font=("Segoe UI", 11),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(pady=(0, 20))
        
        tk.Label(
            content,
            text="Email Address",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w")
        
        email_entry = tk.Entry(
            content,
            font=("Segoe UI", 11),
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightcolor=self.colors["primary"]
        )
        email_entry.pack(fill="x", pady=(5, 20))
        
        def send_reset():
            email = email_entry.get().strip()
            if not email:
                self.show_error_notification("Please enter your email address")
                return
                
            if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                self.show_error_notification("Please enter a valid email address")
                return
                
            query = """
                SELECT u.username, s.staff_name
                FROM users u
                JOIN staff s ON u.user_id = s.user_id
                WHERE s.role = %s
            """
            
            users = self.execute_query(query, (self.selected_role,))
            
            found = None
            for user in users:
                if user.get("staff_name") and email.lower() in user.get("staff_name", "").lower():
                    found = user
                    break
                    
            if found:
                code = str(random.randint(100000, 999999))
                self.reset_codes[email] = {"code": code, "timestamp": datetime.now()}
                
                dialog.destroy()
                
                code_dialog = tk.Toplevel(self.root)
                code_dialog.title("Verification Code")
                code_dialog.geometry("400x300")
                code_dialog.configure(bg=self.colors["white"])
                code_dialog.transient(self.root)
                code_dialog.grab_set()
                
                tk.Label(
                    code_dialog,
                    text="📧 Verification Code",
                    font=("Segoe UI", 16, "bold"),
                    bg=self.colors["white"],
                    fg=self.colors["primary"]
                ).pack(pady=20)
                
                tk.Label(
                    code_dialog,
                    text=f"A verification code has been sent to:\n{email}",
                    font=("Segoe UI", 10),
                    bg=self.colors["white"],
                    fg=self.colors["text"]
                ).pack(pady=10)
                
                tk.Label(
                    code_dialog,
                    text=f"Your code: {code}",
                    font=("Segoe UI", 24, "bold"),
                    bg=self.colors["white"],
                    fg=self.colors["secondary"]
                ).pack(pady=20)
                
                tk.Label(
                    code_dialog,
                    text="(This is a simulation - in production,\nthis code would be sent via email)",
                    font=("Segoe UI", 9),
                    bg=self.colors["white"],
                    fg=self.colors["text_light"]
                ).pack(pady=10)
                
                def proceed_to_reset():
                    code_dialog.destroy()
                    self.verify_reset_code(email, found["username"])
                    
                tk.Button(
                    code_dialog,
                    text="Continue",
                    command=proceed_to_reset,
                    bg=self.colors["primary"],
                    fg="white",
                    font=("Segoe UI", 11, "bold"),
                    padx=30,
                    pady=10,
                    cursor="hand2"
                ).pack(pady=20)
                
            else:
                self.show_error_notification(f"No account found with email {email} for {self.selected_role} role")
                
        tk.Button(
            content,
            text="Send Reset Code",
            command=send_reset,
            bg=self.colors["primary"],
            fg="white",
            font=("Segoe UI", 11, "bold"),
            padx=20,
            pady=10,
            cursor="hand2"
        ).pack(fill="x", pady=(10, 0))
        
        tk.Button(
            content,
            text="Cancel",
            command=dialog.destroy,
            bg=self.colors["white"],
            fg=self.colors["text"],
            font=("Segoe UI", 10),
            bd=0,
            cursor="hand2"
        ).pack(pady=10)
        
        email_entry.focus()
        
    def verify_reset_code(self, email, username):
        dialog = tk.Toplevel(self.root)
        dialog.title("Reset Password")
        dialog.geometry("450x400")
        dialog.configure(bg=self.colors["white"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + self.root.winfo_width()//2 - 225,
            self.root.winfo_rooty() + self.root.winfo_height()//2 - 200
        ))
        
        tk.Label(
            dialog,
            text="Create New Password",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors["white"],
            fg=self.colors["primary"]
        ).pack(pady=20)
        
        tk.Label(
            dialog,
            text=f"Set a new password for {username}",
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(pady=(0, 20))
        
        tk.Label(
            dialog,
            text="New Password",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", padx=30)
        
        new_pass_entry = tk.Entry(
            dialog,
            font=("Segoe UI", 11),
            show="*",
            width=30,
            bd=1,
            relief="solid"
        )
        new_pass_entry.pack(pady=(5, 15), padx=30, fill="x")
        
        tk.Label(
            dialog,
            text="Confirm Password",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", padx=30)
        
        confirm_pass_entry = tk.Entry(
            dialog,
            font=("Segoe UI", 11),
            show="*",
            width=30,
            bd=1,
            relief="solid"
        )
        confirm_pass_entry.pack(pady=(5, 20), padx=30, fill="x")
        
        def update_password():
            new_pass = new_pass_entry.get()
            confirm_pass = confirm_pass_entry.get()
            
            if not new_pass:
                self.show_error_notification("Please enter a new password")
                return
                
            if new_pass != confirm_pass:
                self.show_error_notification("Passwords do not match")
                return
                
            if len(new_pass) < 8:
                self.show_error_notification("Password must be at least 8 characters long")
                return
                
            hashed_password = self.hash_password(new_pass)
            
            query = "UPDATE users SET password = %s WHERE username = %s"
            self.execute_query(query, (hashed_password, username))
            
            if email in self.reset_codes:
                del self.reset_codes[email]
                
            dialog.destroy()
            
            success_dialog = tk.Toplevel(self.root)
            success_dialog.title("Success")
            success_dialog.geometry("400x250")
            success_dialog.configure(bg=self.colors["white"])
            success_dialog.transient(self.root)
            success_dialog.grab_set()
            
            success_dialog.geometry("+%d+%d" % (
                self.root.winfo_rootx() + self.root.winfo_width()//2 - 200,
                self.root.winfo_rooty() + self.root.winfo_height()//2 - 125
            ))
            
            tk.Label(
                success_dialog,
                text="✓ Password Reset Successful!",
                font=("Segoe UI", 16, "bold"),
                bg=self.colors["white"],
                fg=self.colors["success"]
            ).pack(pady=30)
            
            tk.Label(
                success_dialog,
                text="Your password has been reset successfully. You can now login with your new password.",
                font=("Segoe UI", 10),
                bg=self.colors["white"],
                fg=self.colors["text"],
                justify="center"
            ).pack(pady=10)
            
            def close_and_redirect():
                success_dialog.destroy()
                if hasattr(self, 'password_entry'):
                    self.password_entry.delete(0, tk.END)
                    
            tk.Button(
                success_dialog,
                text="Return to Login",
                command=close_and_redirect,
                bg=self.colors["primary"],
                fg="white",
                font=("Segoe UI", 11, "bold"),
                padx=20,
                pady=10,
                cursor="hand2"
            ).pack(pady=20)
            
            success_dialog.after(3000, close_and_redirect)
            
        tk.Button(
            dialog,
            text="Update Password",
            command=update_password,
            bg=self.colors["primary"],
            fg="white",
            font=("Segoe UI", 11, "bold"),
            padx=20,
            pady=10,
            cursor="hand2"
        ).pack(pady=20)
        
        new_pass_entry.focus()
        
    def show_dashboard(self):
        self.clear_window()
        self.root.configure(bg=self.colors["bg"])
        
        main_container = tk.Frame(self.root, bg=self.colors["bg"])
        main_container.pack(fill="both", expand=True)
        
        sidebar = tk.Frame(main_container, bg=self.colors["primary_dark"], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        content_area = tk.Frame(main_container, bg=self.colors["bg"])
        content_area.pack(side="right", fill="both", expand=True)
        
        self.create_sidebar(sidebar)
        self.create_top_navbar(content_area)
        self.create_main_content(content_area)
        
    def create_sidebar(self, parent):
        logo_frame = tk.Frame(parent, bg=self.colors["primary_dark"], height=100)
        logo_frame.pack(fill="x", pady=(20, 0))
        
        avatar_frame = tk.Frame(logo_frame, bg=self.colors["primary_dark"])
        avatar_frame.pack(pady=10)
        
        avatar_label = tk.Label(
            avatar_frame,
            text="👤",
            font=("Segoe UI", 40),
            bg=self.colors["primary_dark"],
            fg="white"
        )
        avatar_label.pack()
        
        tk.Label(
            logo_frame,
            text=self.current_user["name"],
            font=("Segoe UI", 12, "bold"),
            bg=self.colors["primary_dark"],
            fg="white"
        ).pack()
        
        tk.Label(
            logo_frame,
            text=self.current_user["role"].title(),
            font=("Segoe UI", 10),
            bg=self.colors["primary_dark"],
            fg=self.colors["primary_light"]
        ).pack()
        
        nav_frame = tk.Frame(parent, bg=self.colors["primary_dark"])
        nav_frame.pack(fill="x", pady=(30, 0))
        
        menu_items = self.get_menu_items_by_role()
        
        self.nav_buttons = []
        for item in menu_items:
            btn = self.create_nav_button(nav_frame, item["icon"], item["text"], item["command"])
            btn.pack(fill="x", padx=15, pady=5)
            self.nav_buttons.append(btn)
            
        logout_frame = tk.Frame(parent, bg=self.colors["primary_dark"])
        logout_frame.pack(side="bottom", fill="x", pady=(0, 20))
        
        tk.Frame(logout_frame, bg=self.colors["primary_dark"], height=1).pack(fill="x", padx=15, pady=10)
        
        logout_btn = self.create_nav_button(
            logout_frame,
            "🚪",
            "Logout",
            self.confirm_logout,
            danger=True
        )
        logout_btn.pack(fill="x", padx=15, pady=5)
        
    def get_menu_items_by_role(self):
        common_items = [
            {"icon": "📊", "text": "Dashboard", "command": self.show_dashboard_overview},
            {"icon": "📅", "text": "Appointments", "command": self.show_appointments},
            {"icon": "👥", "text": "Patients", "command": self.show_patients},
            {"icon": "💰", "text": "Billing", "command": self.show_billing},
            {"icon": "📈", "text": "Reports", "command": self.show_reports}
        ]
        
        role_specific = {
            "admin": [
                {"icon": "👨‍💼", "text": "Staff Management", "command": self.show_staff_management},
                {"icon": "⚙️", "text": "System Settings", "command": self.show_settings},
                {"icon": "📦", "text": "Inventory", "command": self.show_inventory}
            ],
            "receptionist": [
                {"icon": "📞", "text": "Patient Communication", "command": self.show_communication}
            ],
            "dentist": [
                {"icon": "🦷", "text": "Treatments", "command": self.show_treatments},
                {"icon": "📋", "text": "Medical Records", "command": self.show_records}
            ]
        }
        
        menu_items = common_items.copy()
        if self.current_user["role"] in role_specific:
            menu_items.extend(role_specific[self.current_user["role"]])
            
        return menu_items
        
    def create_nav_button(self, parent, icon, text, command, danger=False):
        btn_frame = tk.Frame(parent, bg=self.colors["primary_dark"])
        
        icon_label = tk.Label(
            btn_frame,
            text=icon,
            font=("Segoe UI", 16),
            bg=self.colors["primary_dark"],
            fg="white" if not danger else self.colors["danger"]
        )
        icon_label.pack(side="left", padx=(10, 10))
        
        text_label = tk.Label(
            btn_frame,
            text=text,
            font=("Segoe UI", 11),
            bg=self.colors["primary_dark"],
            fg="white" if not danger else self.colors["danger"]
        )
        text_label.pack(side="left")
        
        def on_enter(e):
            btn_frame.config(bg=self.colors["primary"])
            icon_label.config(bg=self.colors["primary"])
            text_label.config(bg=self.colors["primary"])
            
        def on_leave(e):
            btn_frame.config(bg=self.colors["primary_dark"])
            icon_label.config(bg=self.colors["primary_dark"])
            text_label.config(bg=self.colors["primary_dark"])
            
        btn_frame.bind("<Enter>", on_enter)
        btn_frame.bind("<Leave>", on_leave)
        btn_frame.bind("<Button-1>", lambda e: command())
        
        icon_label.bind("<Enter>", on_enter)
        icon_label.bind("<Leave>", on_leave)
        icon_label.bind("<Button-1>", lambda e: command())
        
        text_label.bind("<Enter>", on_enter)
        text_label.bind("<Leave>", on_leave)
        text_label.bind("<Button-1>", lambda e: command())
        
        return btn_frame
        
    def create_top_navbar(self, parent):
        navbar = tk.Frame(parent, bg=self.colors["white"], height=60)
        navbar.pack(fill="x")
        navbar.pack_propagate(False)
        
        self.page_title = tk.Label(
            navbar,
            text="Dashboard",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        )
        self.page_title.pack(side="left", padx=30, pady=10)
        
        controls_frame = tk.Frame(navbar, bg=self.colors["white"])
        controls_frame.pack(side="right", padx=20)
        
        self.datetime_label = tk.Label(
            controls_frame,
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["text_light"]
        )
        self.datetime_label.pack(side="left", padx=15)
        self.update_datetime()
        
        notif_btn = tk.Label(
            controls_frame,
            text="🔔",
            font=("Segoe UI", 16),
            bg=self.colors["white"],
            fg=self.colors["text"],
            cursor="hand2"
        )
        notif_btn.pack(side="left", padx=10)
        
        settings_btn = tk.Label(
            controls_frame,
            text="⚙️",
            font=("Segoe UI", 16),
            bg=self.colors["white"],
            fg=self.colors["text"],
            cursor="hand2"
        )
        settings_btn.pack(side="left", padx=10)
        
    def update_datetime(self):
        now = datetime.now()
        current_time = now.strftime("%B %d, %Y | %I:%M %p")
        self.datetime_label.config(text=current_time)
        self.root.after(1000, self.update_datetime)
        
    def create_main_content(self, parent):
        canvas = tk.Canvas(parent, bg=self.colors["bg"], highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors["bg"])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        welcome_frame = tk.Frame(scrollable_frame, bg=self.colors["primary"], height=120)
        welcome_frame.pack(fill="x", padx=20, pady=20)
        welcome_frame.pack_propagate(False)
        
        tk.Label(
            welcome_frame,
            text=f"Welcome back, {self.current_user['name']}! 👋",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors["primary"],
            fg="white"
        ).pack(anchor="w", padx=30, pady=(20, 5))
        
        tk.Label(
            welcome_frame,
            text="Here's what's happening with your dental practice today.",
            font=("Segoe UI", 11),
            bg=self.colors["primary"],
            fg=self.colors["primary_light"]
        ).pack(anchor="w", padx=30)
        
        appointment_count = self.get_today_appointments_count()
        patient_count = self.get_total_patients_count()
        
        stats_frame = tk.Frame(scrollable_frame, bg=self.colors["bg"])
        stats_frame.pack(fill="x", padx=20, pady=20)
        
        stats_data = [
            {"title": "Today's Appointments", "value": str(appointment_count), "icon": "📅", "color": self.colors["primary"], "change": "+0"},
            {"title": "Total Patients", "value": str(patient_count), "icon": "👥", "color": self.colors["secondary"], "change": "+0"},
            {"title": "Pending Bills", "value": "0", "icon": "💰", "color": self.colors["info"], "change": "0"},
            {"title": "Inventory Alerts", "value": "0", "icon": "📦", "color": self.colors["warning"], "change": "0"}
        ]
        
        for stats in stats_data:
            self.create_stats_card(stats_frame, stats)
            
        appointments = self.get_upcoming_appointments()
        if appointments:
            bottom_frame = tk.Frame(scrollable_frame, bg=self.colors["bg"])
            bottom_frame.pack(fill="both", expand=True, padx=20, pady=10)
            
            appointments_frame = tk.Frame(bottom_frame, bg=self.colors["white"], relief="solid", bd=1)
            appointments_frame.pack(fill="both", expand=True)
            
            tk.Label(
                appointments_frame,
                text="Upcoming Appointments",
                font=("Segoe UI", 14, "bold"),
                bg=self.colors["white"],
                fg=self.colors["text"]
            ).pack(anchor="w", padx=15, pady=15)
            
            for appointment in appointments:
                self.create_appointment_item(appointments_frame, appointment)
                
    def get_today_appointments_count(self):
        query = "SELECT COUNT(*) as count FROM appointments WHERE DATE(appointment_date) = CURDATE()"
        result = self.execute_query(query)
        return result[0]['count'] if result else 0
        
    def get_total_patients_count(self):
        query = "SELECT COUNT(*) as count FROM patient"
        result = self.execute_query(query)
        return result[0]['count'] if result else 0
        
    def get_upcoming_appointments(self):
        query = """
            SELECT a.appointment_date, p.patient_name, s.staff_name as doctor_name
            FROM appointments a
            JOIN patient p ON a.patient_id = p.patient_id
            LEFT JOIN staff s ON s.role = 'dentist'
            WHERE a.appointment_date >= NOW()
            ORDER BY a.appointment_date ASC
            LIMIT 5
        """
        return self.execute_query(query) or []
        
    def create_stats_card(self, parent, stats):
        card = tk.Frame(parent, bg=self.colors["white"], relief="solid", bd=1, width=250, height=120)
        card.pack(side="left", padx=5, fill="x", expand=True)
        card.pack_propagate(False)
        
        icon_label = tk.Label(
            card,
            text=stats["icon"],
            font=("Segoe UI", 32),
            bg=self.colors["white"],
            fg=stats["color"]
        )
        icon_label.place(x=15, y=15)
        
        value_label = tk.Label(
            card,
            text=stats["value"],
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        )
        value_label.place(x=80, y=15)
        
        change_color = self.colors["success"] if stats["change"].startswith("+") else self.colors["text_light"]
        change_label = tk.Label(
            card,
            text=stats["change"],
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=change_color
        )
        change_label.place(x=80, y=50)
        
        title_label = tk.Label(
            card,
            text=stats["title"],
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["text_light"]
        )
        title_label.place(x=80, y=75)
        
    def create_appointment_item(self, parent, appointment):
        item_frame = tk.Frame(parent, bg=self.colors["white"])
        item_frame.pack(fill="x", padx=15, pady=8)
        
        time_str = appointment['appointment_date'].strftime("%I:%M %p") if hasattr(appointment['appointment_date'], 'strftime') else str(appointment['appointment_date'])
        
        time_badge = tk.Label(
            item_frame,
            text=time_str,
            font=("Segoe UI", 9, "bold"),
            bg=self.colors["primary_light"],
            fg="white",
            padx=8,
            pady=3
        )
        time_badge.pack(side="left", padx=(0, 10))
        
        details_frame = tk.Frame(item_frame, bg=self.colors["white"])
        details_frame.pack(side="left", fill="x", expand=True)
        
        tk.Label(
            details_frame,
            text=appointment['patient_name'],
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w")
        
        doctor_name = appointment.get('doctor_name', 'Dr. Smith')
        tk.Label(
            details_frame,
            text=f"Dr. {doctor_name}",
            font=("Segoe UI", 9),
            bg=self.colors["white"],
            fg=self.colors["text_light"]
        ).pack(anchor="w")
        
    def confirm_logout(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Confirm Logout")
        dialog.geometry("400x200")
        dialog.configure(bg=self.colors["white"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + self.root.winfo_width()//2 - 200,
            self.root.winfo_rooty() + self.root.winfo_height()//2 - 100
        ))
        
        tk.Label(
            dialog,
            text="🚪 Confirm Logout",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors["white"],
            fg=self.colors["primary"]
        ).pack(pady=20)
        
        tk.Label(
            dialog,
            text="Are you sure you want to logout?\nAny unsaved changes will be lost.",
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["text"],
            justify="center"
        ).pack(pady=10)
        
        btn_frame = tk.Frame(dialog, bg=self.colors["white"])
        btn_frame.pack(pady=20)
        
        tk.Button(
            btn_frame,
            text="Logout",
            command=lambda: [dialog.destroy(), self.show_login()],
            bg=self.colors["danger"],
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=20,
            pady=8,
            cursor="hand2"
        ).pack(side="left", padx=10)
        
        tk.Button(
            btn_frame,
            text="Cancel",
            command=dialog.destroy,
            bg=self.colors["white"],
            fg=self.colors["text"],
            font=("Segoe UI", 10),
            padx=20,
            pady=8,
            cursor="hand2"
        ).pack(side="left", padx=10)
        
    def show_dashboard_overview(self):
        self.page_title.config(text="Dashboard")
        
    def show_appointments(self):
        self.page_title.config(text="Appointments")
        messagebox.showinfo("Appointments", "Appointments section - Coming soon!")
        
    def show_patients(self):
        self.page_title.config(text="Patients")
        messagebox.showinfo("Patients", "Patients section - Coming soon!")
        
    def show_billing(self):
        self.page_title.config(text="Billing")
        messagebox.showinfo("Billing", "Billing section - Coming soon!")
        
    def show_reports(self):
        self.page_title.config(text="Reports")
        messagebox.showinfo("Reports", "Reports section - Coming soon!")
        
    def show_staff_management(self):
        self.page_title.config(text="Staff Management")
        messagebox.showinfo("Staff Management", "Staff management section - Coming soon!")
        
    def show_settings(self):
        self.page_title.config(text="Settings")
        messagebox.showinfo("Settings", "Settings section - Coming soon!")
        
    def show_inventory(self):
        self.page_title.config(text="Inventory")
        messagebox.showinfo("Inventory", "Inventory section - Coming soon!")
        
    def show_communication(self):
        self.page_title.config(text="Patient Communication")
        messagebox.showinfo("Communication", "Communication section - Coming soon!")
        
    def show_treatments(self):
        self.page_title.config(text="Treatments")
        messagebox.showinfo("Treatments", "Treatments section - Coming soon!")
        
    def show_records(self):
        self.page_title.config(text="Medical Records")
        messagebox.showinfo("Medical Records", "Medical records section - Coming soon!")
        
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
            
    def run(self):
        self.show_login()
        self.root.mainloop()


if __name__ == "__main__":
    root = tk.Tk()
    app = EnhancedLoginGUI(root)
    app.run()