import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import random
import re
from datetime import datetime
import hashlib

class EnhancedLoginGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("DentalClinic Pro - Login")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)
        
        # Enhanced color scheme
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
            "hover_primary": "#3A6F9A",  # Added hover color
            "hover_secondary": "#1AB89E",  # Added hover color
            "hover_info": "#2EB5D0"  # Added hover color
        }
        
        self.selected_role = None
        self.reset_codes = {}
        self.login_attempts = {}
        self.current_user = None
        self.role_buttons = {}  # Initialize role_buttons dictionary
        
        # Load saved credentials if any
        self.load_saved_credentials()
        
    def load_saved_credentials(self):
        """Load saved credentials from file (simulated)"""
        # In production, use secure storage
        self.saved_credentials = {
            "username": "",
            "remember": False
        }
        
    def show_login(self):
        self.clear_window()
        self.root.configure(bg=self.colors["bg"])
        
        # Create main container with split screen design
        main_container = tk.Frame(self.root, bg=self.colors["bg"])
        main_container.pack(fill="both", expand=True)
        
        # Left panel - Branding/Info
        left_panel = tk.Frame(main_container, bg=self.colors["primary"], width=400)
        left_panel.pack(side="left", fill="both", expand=True)
        left_panel.pack_propagate(False)
        
        # Right panel - Login form
        right_panel = tk.Frame(main_container, bg=self.colors["white"])
        right_panel.pack(side="right", fill="both", expand=True)
        
        # Left panel content
        self.create_left_panel(left_panel)
        
        # Right panel content
        self.create_right_panel(right_panel)
        
    def create_left_panel(self, parent):
        """Create left panel with branding and features"""
        # Logo and title
        logo_frame = tk.Frame(parent, bg=self.colors["primary"])
        logo_frame.pack(expand=True)
        
        # Animated dental icon (simulated with text)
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
        
        # Features list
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
        
        # Version info
        tk.Label(
            parent,
            text="Version 3.0.0 | © 2024 DentalClinic Pro",
            font=("Segoe UI", 9),
            bg=self.colors["primary"],
            fg=self.colors["primary_light"]
        ).pack(side="bottom", pady=20)
        
    def create_right_panel(self, parent):
        """Create right panel with login form"""
        # Scrollable frame for form
        canvas = tk.Canvas(parent, bg=self.colors["white"], highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors["white"])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Welcome message
        welcome_frame = tk.Frame(scrollable_frame, bg=self.colors["white"])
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
        
        # Form container
        form_frame = tk.Frame(scrollable_frame, bg=self.colors["white"])
        form_frame.pack(fill="x", pady=20, padx=50)
        
        # Role selection with better styling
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
            
            # Store button info for hover effects
            self.role_buttons[role] = {
                "button": btn,
                "color": color,
                "hover_color": hover_color
            }
        
        # Credentials frame
        self.cred_frame = tk.Frame(form_frame, bg=self.colors["white"])
        self.cred_frame.pack(fill="x", pady=20)
        
        # Username field
        self.create_username_field()
        
        # Password field
        self.create_password_field()
        
        # Additional options
        self.create_options_frame()
        
        # Login button
        self.create_login_button()
        
        # Help section
        self.create_help_section(form_frame)
        
        # Initially hide credential fields
        self.hide_cred_fields()
        
    def create_username_field(self):
        """Create styled username field"""
        self.username_container = tk.Frame(self.cred_frame, bg=self.colors["white"])
        
        tk.Label(
            self.username_container,
            text="Username",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        # Entry with icon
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
        
        # Clear button
        self.clear_username_btn = tk.Label(
            entry_frame,
            text="✖",
            bg=self.colors["white"],
            fg=self.colors["text_light"],
            cursor="hand2",
            font=("Segoe UI", 10)
        )
        self.clear_username_btn.bind("<Button-1>", lambda e: self.username_entry.delete(0, tk.END))
        
        # Load saved username
        if self.saved_credentials.get("username"):
            self.username_entry.insert(0, self.saved_credentials["username"])
            
    def create_password_field(self):
        """Create styled password field with strength meter"""
        self.password_container = tk.Frame(self.cred_frame, bg=self.colors["white"])
        
        tk.Label(
            self.password_container,
            text="Password",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        # Entry with icon and toggle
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
        
        # Password strength meter
        self.strength_frame = tk.Frame(self.password_container, bg=self.colors["white"])
        self.strength_meter = tk.Canvas(self.strength_frame, height=4, bg=self.colors["border"], highlightthickness=0)
        self.strength_meter.pack(fill="x", pady=(5, 0))
        
        self.password_entry.bind('<KeyRelease>', self.update_password_strength)
        
    def update_password_strength(self, event=None):
        """Update password strength indicator"""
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
            
        # Update strength meter
        self.strength_meter.delete("all")
        if strength > 0:
            if strength <= 25:
                color = "#DC3545"  # Weak - Red
            elif strength <= 50:
                color = "#FFC107"  # Medium - Yellow
            else:
                color = "#28A745"  # Strong - Green
                
            self.strength_meter.create_rectangle(0, 0, strength * 3, 4, fill=color, outline="")
            
    def create_options_frame(self):
        """Create remember me and forgot password options"""
        options_frame = tk.Frame(self.cred_frame, bg=self.colors["white"])
        options_frame.pack(fill="x", pady=(0, 15))
        
        # Remember me checkbox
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
        
        # Forgot password link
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
        """Create animated login button"""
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
        
        # Hover effects
        def on_enter(e):
            if self.login_btn.cget("state") != "disabled":
                self.login_btn.config(bg=self.colors["primary_dark"])
                
        def on_leave(e):
            if self.login_btn.cget("state") != "disabled":
                self.login_btn.config(bg=self.colors["primary"])
                
        self.login_btn.bind("<Enter>", on_enter)
        self.login_btn.bind("<Leave>", on_leave)
        
    def create_help_section(self, parent):
        """Create help and support section"""
        help_frame = tk.Frame(parent, bg=self.colors["white"])
        help_frame.pack(fill="x", pady=(20, 0))
        
        separator = tk.Frame(help_frame, bg=self.colors["border"], height=1)
        separator.pack(fill="x", pady=(20, 15))
        
        # Support links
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
        """Hide credential fields initially"""
        self.username_container.pack_forget()
        self.password_container.pack_forget()
        
    def show_cred_fields(self):
        """Show credential fields with animation"""
        self.username_container.pack(fill="x", pady=(0, 15))
        self.password_container.pack(fill="x", pady=(0, 15))
        
        # Set focus to username
        self.username_entry.focus()
        
    def on_role_selected(self, role, color, hover_color):
        """Handle role selection with animation"""
        self.selected_role = role
        self.role_var.set(role)
        
        # Update button styles
        for r, btn_info in self.role_buttons.items():
            btn = btn_info["button"]
            btn.config(bg=self.colors["white"])
            if r == role:
                btn.config(bg=self.colors["primary_light"], fg="white")
                
                # Add hover effects for selected button
                def on_enter_selected(e, b=btn, hc=hover_color):
                    b.config(bg=hc)
                    
                def on_leave_selected(e, b=btn, c=self.colors["primary_light"]):
                    b.config(bg=c)
                    
                btn.unbind("<Enter>")
                btn.unbind("<Leave>")
                btn.bind("<Enter>", on_enter_selected)
                btn.bind("<Leave>", on_leave_selected)
            else:
                # Reset hover effects for non-selected buttons
                btn.unbind("<Enter>")
                btn.unbind("<Leave>")
                
                def on_enter_normal(e, b=btn, c=btn_info["color"], hc=btn_info["hover_color"]):
                    b.config(bg=hc, fg="white")
                    
                def on_leave_normal(e, b=btn, c=btn_info["color"]):
                    b.config(bg=self.colors["white"], fg=c)
                    
                btn.bind("<Enter>", on_enter_normal)
                btn.bind("<Leave>", on_leave_normal)
                
        # Show credential fields
        self.show_cred_fields()
        
        # Clear previous entries
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.password_entry.config(show="*")
        self.password_visible = False
        self.toggle_password_btn.config(text="👁️")
        
    def toggle_password(self, event=None):
        """Toggle password visibility"""
        if self.password_visible:
            self.password_entry.config(show="*")
            self.toggle_password_btn.config(text="👁️")
            self.password_visible = False
        else:
            self.password_entry.config(show="")
            self.toggle_password_btn.config(text="🙈")
            self.password_visible = True
            
    def do_login(self):
        """Enhanced login with validation and security"""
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
            
        # Check login attempts
        ip_key = f"{self.selected_role}_{username}"
        if ip_key in self.login_attempts and self.login_attempts[ip_key] >= 5:
            messagebox.showerror("Account Locked", 
                               "Too many failed attempts. Please try again after 15 minutes.")
            return
            
        # Show loading state
        self.login_btn.config(text="⏳ Signing in...", state="disabled")
        self.root.update()
        
        # Simulate async login
        self.root.after(800, lambda: self.validate_login(username, password, ip_key))
        
    def validate_login(self, username, password, ip_key):
        """Validate login credentials"""
        # Replace with your actual database validation
        users_db = {
            "admin": [
                {"username": "admin", "password": self.hash_password("admin123"), "name": "System Administrator", 
                 "email": "admin@dentalclinic.com", "avatar": "👨‍💼", "last_login": None}
            ],
            "receptionist": [
                {"username": "reception", "password": self.hash_password("recep123"), "name": "Jane Smith", 
                 "email": "reception@dentalclinic.com", "avatar": "👩‍💼", "last_login": None}
            ],
            "dentist": [
                {"username": "dr.smith", "password": self.hash_password("dentist123"), "name": "Dr. John Smith", 
                 "email": "dr.smith@dentalclinic.com", "avatar": "🦷", "last_login": None}
            ]
        }
        
        valid = False
        user_info = None
        
        for user in users_db.get(self.selected_role, []):
            if user["username"] == username and user["password"] == self.hash_password(password):
                valid = True
                user_info = user.copy()
                break
                
        if valid:
            # Reset login attempts
            if ip_key in self.login_attempts:
                del self.login_attempts[ip_key]
                
            # Update last login
            user_info["last_login"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            self.current_user = {
                "role": self.selected_role,
                "name": user_info["name"],
                "username": username,
                "email": user_info["email"],
                "avatar": user_info["avatar"],
                "last_login": user_info["last_login"]
            }
            
            # Save credentials if remember me is checked
            if self.remember_var.get():
                self.save_credentials(username)
                
            # Show success message
            self.show_success_notification(f"Welcome back, {user_info['name']}!")
            
            # Redirect to dashboard
            self.root.after(500, self.show_dashboard)
        else:
            # Increment login attempts
            self.login_attempts[ip_key] = self.login_attempts.get(ip_key, 0) + 1
            remaining = 5 - self.login_attempts[ip_key]
            
            self.login_btn.config(text="Sign In", state="normal")
            self.show_error_notification(
                f"Invalid username or password for {self.selected_role.title()}\n"
                f"{remaining} attempts remaining"
            )
            
    def hash_password(self, password):
        """Hash password for security"""
        return hashlib.sha256(password.encode()).hexdigest()
        
    def save_credentials(self, username):
        """Save credentials securely"""
        # In production, use secure encryption
        self.saved_credentials = {
            "username": username,
            "remember": True
        }
        
    def show_error_notification(self, message):
        """Show error notification"""
        # Create toast notification
        toast = tk.Toplevel(self.root)
        toast.title("")
        toast.configure(bg=self.colors["danger"])
        toast.overrideredirect(True)
        
        # Position at top right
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
        
        # Auto close after 3 seconds
        toast.after(3000, toast.destroy)
        
    def show_success_notification(self, message):
        """Show success notification"""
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
        """Enhanced password reset with email simulation"""
        if not self.selected_role:
            self.show_error_notification("Please select a role first")
            return
            
        # Create modal dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Reset Password")
        dialog.geometry("450x350")
        dialog.configure(bg=self.colors["white"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + self.root.winfo_width()//2 - 225,
            self.root.winfo_rooty() + self.root.winfo_height()//2 - 175
        ))
        
        # Header
        header = tk.Frame(dialog, bg=self.colors["primary"], height=80)
        header.pack(fill="x")
        
        tk.Label(
            header,
            text="🔐 Password Reset",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors["primary"],
            fg="white"
        ).pack(pady=25)
        
        # Content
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
                
            # Validate email format
            if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                self.show_error_notification("Please enter a valid email address")
                return
                
            # Simulate finding user
            users_db = {
                "admin": [{"email": "admin@dentalclinic.com", "username": "admin"}],
                "receptionist": [{"email": "reception@dentalclinic.com", "username": "reception"}],
                "dentist": [{"email": "dr.smith@dentalclinic.com", "username": "dr.smith"}]
            }
            
            found = None
            for user in users_db.get(self.selected_role, []):
                if user["email"].lower() == email.lower():
                    found = user
                    break
                    
            if found:
                # Generate reset code
                code = str(random.randint(100000, 999999))
                self.reset_codes[email] = {"code": code, "timestamp": datetime.now()}
                
                dialog.destroy()
                
                # Show code in dialog (simulated email)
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
        """Verify reset code and set new password"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Reset Password")
        dialog.geometry("450x450")
        dialog.configure(bg=self.colors["white"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + self.root.winfo_width()//2 - 225,
            self.root.winfo_rooty() + self.root.winfo_height()//2 - 225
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
        
        # New password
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
        
        # Confirm password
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
        
        # Password requirements
        requirements_frame = tk.Frame(dialog, bg=self.colors["white"])
        requirements_frame.pack(pady=10, padx=30)
        
        requirements = [
            "✓ At least 8 characters long",
            "✓ Contains at least one uppercase letter",
            "✓ Contains at least one number",
            "✓ Contains at least one special character"
        ]
        
        self.req_labels = []
        for req in requirements:
            label = tk.Label(
                requirements_frame,
                text=req,
                font=("Segoe UI", 9),
                bg=self.colors["white"],
                fg=self.colors["text_light"],
                anchor="w"
            )
            label.pack(fill="x", pady=2)
            self.req_labels.append(label)
            
        def check_requirements(event=None):
            password = new_pass_entry.get()
            checks = [
                len(password) >= 8,
                bool(re.search(r'[A-Z]', password)),
                bool(re.search(r'[0-9]', password)),
                bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
            ]
            
            for i, (check, label) in enumerate(zip(checks, self.req_labels)):
                if check:
                    label.config(fg=self.colors["success"])
                else:
                    label.config(fg=self.colors["text_light"])
                    
        new_pass_entry.bind('<KeyRelease>', check_requirements)
        
        def update_password():
            new_pass = new_pass_entry.get()
            confirm_pass = confirm_pass_entry.get()
            
            # Validate password
            if not new_pass:
                self.show_error_notification("Please enter a new password")
                return
                
            if new_pass != confirm_pass:
                self.show_error_notification("Passwords do not match")
                return
                
            # Check password strength
            if len(new_pass) < 8:
                self.show_error_notification("Password must be at least 8 characters long")
                return
                
            if not re.search(r'[A-Z]', new_pass):
                self.show_error_notification("Password must contain at least one uppercase letter")
                return
                
            if not re.search(r'[0-9]', new_pass):
                self.show_error_notification("Password must contain at least one number")
                return
                
            if not re.search(r'[!@#$%^&*(),.?":{}|<>]', new_pass):
                self.show_error_notification("Password must contain at least one special character")
                return
                
            # Update password in database (simulated)
            # In production, update your actual database
            users_db = {
                "admin": [{"username": "admin", "password": self.hash_password("admin123")}],
                "receptionist": [{"username": "reception", "password": self.hash_password("recep123")}],
                "dentist": [{"username": "dr.smith", "password": self.hash_password("dentist123")}]
            }
            
            # Find and update user
            for user in users_db.get(self.selected_role, []):
                if user["username"] == username:
                    user["password"] = self.hash_password(new_pass)
                    break
                    
            # Clear reset code
            if email in self.reset_codes:
                del self.reset_codes[email]
                
            dialog.destroy()
            
            # Show success and redirect to login
            success_dialog = tk.Toplevel(self.root)
            success_dialog.title("Success")
            success_dialog.geometry("400x250")
            success_dialog.configure(bg=self.colors["white"])
            success_dialog.transient(self.root)
            success_dialog.grab_set()
            
            # Center dialog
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
                text=f"Your password has been reset successfully.\nYou can now login with your new password.",
                font=("Segoe UI", 10),
                bg=self.colors["white"],
                fg=self.colors["text"],
                justify="center"
            ).pack(pady=10)
            
            def close_and_redirect():
                success_dialog.destroy()
                # Clear password field if it exists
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
            
            # Auto close after 3 seconds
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
        """Enhanced professional dashboard"""
        self.clear_window()
        self.root.configure(bg=self.colors["bg"])
        
        # Create main dashboard container
        main_container = tk.Frame(self.root, bg=self.colors["bg"])
        main_container.pack(fill="both", expand=True)
        
        # Sidebar
        sidebar = tk.Frame(main_container, bg=self.colors["primary_dark"], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        # Main content area
        content_area = tk.Frame(main_container, bg=self.colors["bg"])
        content_area.pack(side="right", fill="both", expand=True)
        
        # Create sidebar content
        self.create_sidebar(sidebar)
        
        # Create top navigation bar
        self.create_top_navbar(content_area)
        
        # Create main content
        self.create_main_content(content_area)
        
    def create_sidebar(self, parent):
        """Create professional sidebar navigation"""
        # Logo area
        logo_frame = tk.Frame(parent, bg=self.colors["primary_dark"], height=100)
        logo_frame.pack(fill="x", pady=(20, 0))
        
        # Avatar circle
        avatar_frame = tk.Frame(logo_frame, bg=self.colors["primary_dark"])
        avatar_frame.pack(pady=10)
        
        avatar_label = tk.Label(
            avatar_frame,
            text=self.current_user.get("avatar", "👤"),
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
        
        # Navigation menu
        nav_frame = tk.Frame(parent, bg=self.colors["primary_dark"])
        nav_frame.pack(fill="x", pady=(30, 0))
        
        # Menu items based on role
        menu_items = self.get_menu_items_by_role()
        
        self.nav_buttons = []
        for item in menu_items:
            btn = self.create_nav_button(nav_frame, item["icon"], item["text"], item["command"])
            btn.pack(fill="x", padx=15, pady=5)
            self.nav_buttons.append(btn)
            
        # Logout button at bottom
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
        """Get menu items based on user role"""
        common_items = [
            {"icon": "📊", "text": "Dashboard", "command": self.show_dashboard_overview},
            {"icon": "📅", "text": "Appointments", "command": self.show_appointments},
            {"icon": "👥", "text": "Patients", "command": self.show_patients},
            {"icon": "📈", "text": "Reports", "command": self.show_reports}
        ]
        
        role_specific = {
            "admin": [
                {"icon": "👨‍💼", "text": "Staff Management", "command": self.show_staff_management},
                {"icon": "⚙️", "text": "System Settings", "command": self.show_settings},
                {"icon": "💰", "text": "Financial Reports", "command": self.show_financials}
            ],
            "receptionist": [
                {"icon": "💳", "text": "Billing", "command": self.show_billing},
                {"icon": "📞", "text": "Patient Communication", "command": self.show_communication}
            ],
            "dentist": [
                {"icon": "🦷", "text": "Treatments", "command": self.show_treatments},
                {"icon": "📋", "text": "Medical Records", "command": self.show_records},
                {"icon": "💊", "text": "Prescriptions", "command": self.show_prescriptions}
            ]
        }
        
        menu_items = common_items.copy()
        if self.current_user["role"] in role_specific:
            menu_items.extend(role_specific[self.current_user["role"]])
            
        return menu_items
        
    def create_nav_button(self, parent, icon, text, command, danger=False):
        """Create styled navigation button"""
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
        """Create top navigation bar"""
        navbar = tk.Frame(parent, bg=self.colors["white"], height=60)
        navbar.pack(fill="x")
        navbar.pack_propagate(False)
        
        # Page title
        self.page_title = tk.Label(
            navbar,
            text="Dashboard",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        )
        self.page_title.pack(side="left", padx=30, pady=10)
        
        # Right side controls
        controls_frame = tk.Frame(navbar, bg=self.colors["white"])
        controls_frame.pack(side="right", padx=20)
        
        # Date and time
        self.datetime_label = tk.Label(
            controls_frame,
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["text_light"]
        )
        self.datetime_label.pack(side="left", padx=15)
        self.update_datetime()
        
        # Notifications
        notif_btn = tk.Label(
            controls_frame,
            text="🔔",
            font=("Segoe UI", 16),
            bg=self.colors["white"],
            fg=self.colors["text"],
            cursor="hand2"
        )
        notif_btn.pack(side="left", padx=10)
        
        # Settings shortcut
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
        """Update date and time display"""
        now = datetime.now()
        current_time = now.strftime("%B %d, %Y | %I:%M %p")
        self.datetime_label.config(text=current_time)
        self.root.after(1000, self.update_datetime)
        
    def create_main_content(self, parent):
        """Create main content area with cards and widgets"""
        # Content container with scrollbar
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
        
        # Welcome banner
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
            text=f"Here's what's happening with your dental practice today.",
            font=("Segoe UI", 11),
            bg=self.colors["primary"],
            fg=self.colors["primary_light"]
        ).pack(anchor="w", padx=30)
        
        # Stats cards
        stats_frame = tk.Frame(scrollable_frame, bg=self.colors["bg"])
        stats_frame.pack(fill="x", padx=20, pady=20)
        
        stats_data = [
            {"title": "Today's Appointments", "value": "12", "icon": "📅", "color": self.colors["primary"], "change": "+2"},
            {"title": "Total Patients", "value": "1,234", "icon": "👥", "color": self.colors["secondary"], "change": "+15"},
            {"title": "Revenue Today", "value": "$2,450", "icon": "💰", "color": self.colors["info"], "change": "+8%"},
            {"title": "Pending Tasks", "value": "3", "icon": "📋", "color": self.colors["warning"], "change": "-2"}
        ]
        
        for stats in stats_data:
            self.create_stats_card(stats_frame, stats)
            
        # Recent activity and upcoming appointments
        bottom_frame = tk.Frame(scrollable_frame, bg=self.colors["bg"])
        bottom_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Recent activity
        activity_frame = tk.Frame(bottom_frame, bg=self.colors["white"], relief="solid", bd=1)
        activity_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        tk.Label(
            activity_frame,
            text="Recent Activity",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", padx=15, pady=15)
        
        activities = [
            {"time": "10:30 AM", "action": "New patient registered", "user": "Receptionist"},
            {"time": "09:45 AM", "action": "Appointment completed", "user": "Dr. Smith"},
            {"time": "09:00 AM", "action": "Payment received", "user": "System"},
            {"time": "08:30 AM", "action": "Staff meeting", "user": "Admin"}
        ]
        
        for activity in activities:
            self.create_activity_item(activity_frame, activity)
            
        # Upcoming appointments
        appointments_frame = tk.Frame(bottom_frame, bg=self.colors["white"], relief="solid", bd=1)
        appointments_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        tk.Label(
            appointments_frame,
            text="Upcoming Appointments",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w", padx=15, pady=15)
        
        appointments = [
            {"time": "11:00 AM", "patient": "John Doe", "doctor": "Dr. Smith", "type": "Checkup"},
            {"time": "01:30 PM", "patient": "Jane Smith", "doctor": "Dr. Johnson", "type": "Root Canal"},
            {"time": "03:00 PM", "patient": "Mike Brown", "doctor": "Dr. Smith", "type": "Cleaning"}
        ]
        
        for appointment in appointments:
            self.create_appointment_item(appointments_frame, appointment)
            
    def create_stats_card(self, parent, stats):
        """Create statistics card"""
        card = tk.Frame(parent, bg=self.colors["white"], relief="solid", bd=1, width=250, height=120)
        card.pack(side="left", padx=5, fill="x", expand=True)
        card.pack_propagate(False)
        
        # Icon
        icon_label = tk.Label(
            card,
            text=stats["icon"],
            font=("Segoe UI", 32),
            bg=self.colors["white"],
            fg=stats["color"]
        )
        icon_label.place(x=15, y=15)
        
        # Value
        value_label = tk.Label(
            card,
            text=stats["value"],
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        )
        value_label.place(x=80, y=15)
        
        # Change indicator
        change_color = self.colors["success"] if stats["change"].startswith("+") else self.colors["danger"]
        change_label = tk.Label(
            card,
            text=stats["change"],
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["white"],
            fg=change_color
        )
        change_label.place(x=80, y=50)
        
        # Title
        title_label = tk.Label(
            card,
            text=stats["title"],
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["text_light"]
        )
        title_label.place(x=80, y=75)
        
    def create_activity_item(self, parent, activity):
        """Create activity list item"""
        item_frame = tk.Frame(parent, bg=self.colors["white"])
        item_frame.pack(fill="x", padx=15, pady=8)
        
        tk.Label(
            item_frame,
            text=activity["time"],
            font=("Segoe UI", 9, "bold"),
            bg=self.colors["white"],
            fg=self.colors["primary"]
        ).pack(anchor="w")
        
        tk.Label(
            item_frame,
            text=activity["action"],
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w")
        
        tk.Label(
            item_frame,
            text=f"by {activity['user']}",
            font=("Segoe UI", 8),
            bg=self.colors["white"],
            fg=self.colors["text_light"]
        ).pack(anchor="w")
        
        # Separator
        if activity != parent.winfo_children()[-1]:
            tk.Frame(parent, bg=self.colors["border"], height=1).pack(fill="x", padx=15)
            
    def create_appointment_item(self, parent, appointment):
        """Create appointment list item"""
        item_frame = tk.Frame(parent, bg=self.colors["white"])
        item_frame.pack(fill="x", padx=15, pady=8)
        
        # Time badge
        time_badge = tk.Label(
            item_frame,
            text=appointment["time"],
            font=("Segoe UI", 9, "bold"),
            bg=self.colors["primary_light"],
            fg="white",
            padx=8,
            pady=3
        )
        time_badge.pack(side="left", padx=(0, 10))
        
        # Details
        details_frame = tk.Frame(item_frame, bg=self.colors["white"])
        details_frame.pack(side="left", fill="x", expand=True)
        
        tk.Label(
            details_frame,
            text=appointment["patient"],
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["white"],
            fg=self.colors["text"]
        ).pack(anchor="w")
        
        tk.Label(
            details_frame,
            text=f"{appointment['doctor']} • {appointment['type']}",
            font=("Segoe UI", 9),
            bg=self.colors["white"],
            fg=self.colors["text_light"]
        ).pack(anchor="w")
        
        # Separator
        if appointment != parent.winfo_children()[-1]:
            tk.Frame(parent, bg=self.colors["border"], height=1).pack(fill="x", padx=15)
            
    def confirm_logout(self):
        """Show logout confirmation dialog"""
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
        
    # Dashboard section methods (placeholders for actual implementations)
    def show_dashboard_overview(self):
        """Show dashboard overview"""
        self.page_title.config(text="Dashboard")
        # Refresh main content with dashboard view
        
    def show_appointments(self):
        """Show appointments section"""
        self.page_title.config(text="Appointments")
        messagebox.showinfo("Appointments", "Appointments section - Coming soon!")
        
    def show_patients(self):
        """Show patients section"""
        self.page_title.config(text="Patients")
        messagebox.showinfo("Patients", "Patients section - Coming soon!")
        
    def show_reports(self):
        """Show reports section"""
        self.page_title.config(text="Reports")
        messagebox.showinfo("Reports", "Reports section - Coming soon!")
        
    def show_staff_management(self):
        """Show staff management section"""
        self.page_title.config(text="Staff Management")
        messagebox.showinfo("Staff Management", "Staff management section - Coming soon!")
        
    def show_settings(self):
        """Show settings section"""
        self.page_title.config(text="Settings")
        messagebox.showinfo("Settings", "Settings section - Coming soon!")
        
    def show_financials(self):
        """Show financial reports"""
        self.page_title.config(text="Financial Reports")
        messagebox.showinfo("Financial Reports", "Financial reports section - Coming soon!")
        
    def show_billing(self):
        """Show billing section"""
        self.page_title.config(text="Billing")
        messagebox.showinfo("Billing", "Billing section - Coming soon!")
        
    def show_communication(self):
        """Show communication section"""
        self.page_title.config(text="Patient Communication")
        messagebox.showinfo("Communication", "Communication section - Coming soon!")
        
    def show_treatments(self):
        """Show treatments section"""
        self.page_title.config(text="Treatments")
        messagebox.showinfo("Treatments", "Treatments section - Coming soon!")
        
    def show_records(self):
        """Show medical records section"""
        self.page_title.config(text="Medical Records")
        messagebox.showinfo("Medical Records", "Medical records section - Coming soon!")
        
    def show_prescriptions(self):
        """Show prescriptions section"""
        self.page_title.config(text="Prescriptions")
        messagebox.showinfo("Prescriptions", "Prescriptions section - Coming soon!")
        
    def clear_window(self):
        """Clear all widgets from window"""
        for widget in self.root.winfo_children():
            widget.destroy()
            
    def run(self):
        """Run the application"""
        self.show_login()
        self.root.mainloop()


# Run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = EnhancedLoginGUI(root)
    app.run()