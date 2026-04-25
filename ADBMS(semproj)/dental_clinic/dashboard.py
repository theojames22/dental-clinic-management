from tkinter import *
from tkinter import messagebox
from datetime import datetime
from databasepy import *
from style import *

class DashboardGUI:
    def __init__(self, root, db, current_user):
        self.root = root
        self.db = db
        self.current_user = current_user
        self.nav_buttons = []
        
    def show(self):
        self.clear_window()
        self.root.configure(bg=Config.COLORS["bg"])
        
        main_container = Frame(self.root, bg=Config.COLORS["bg"])
        main_container.pack(fill="both", expand=True)
        
        sidebar = Frame(main_container, bg=Config.COLORS["primary_dark"], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        content_area = Frame(main_container, bg=Config.COLORS["bg"])
        content_area.pack(side="right", fill="both", expand=True)
        
        self.create_sidebar(sidebar)
        self.create_top_navbar(content_area)
        self.create_main_content(content_area)
    
    def create_sidebar(self, parent):
        logo_frame = Frame(parent, bg=Config.COLORS["primary_dark"], height=100)
        logo_frame.pack(fill="x", pady=(20, 0))
        
        avatar_frame = Frame(logo_frame, bg=Config.COLORS["primary_dark"])
        avatar_frame.pack(pady=10)
        
        avatar_label = Label(avatar_frame, text="👤", font=("Segoe UI", 40),
                                bg=Config.COLORS["primary_dark"], fg="white")
        avatar_label.pack()
        
        Label(logo_frame, text=self.current_user["name"], font=("Segoe UI", 12, "bold"),
                bg=Config.COLORS["primary_dark"], fg="white").pack()
        
        Label(logo_frame, text=self.current_user["role"].title(), font=("Segoe UI", 10),
                bg=Config.COLORS["primary_dark"], fg=Config.COLORS["primary_light"]).pack()
        
        nav_frame = Frame(parent, bg=Config.COLORS["primary_dark"])
        nav_frame.pack(fill="x", pady=(30, 0))
        
        menu_items = self.get_menu_items_by_role()
        
        for item in menu_items:
            btn = self.create_nav_button(nav_frame, item["icon"], item["text"], item["command"])
            btn.pack(fill="x", padx=15, pady=5)
            self.nav_buttons.append(btn)
        
        logout_frame = Frame(parent, bg=Config.COLORS["primary_dark"])
        logout_frame.pack(side="bottom", fill="x", pady=(0, 20))
        
        Frame(logout_frame, bg=Config.COLORS["primary_dark"], height=1).pack(fill="x", padx=15, pady=10)
        
        logout_btn = self.create_nav_button(logout_frame, "🚪", "Logout", self.confirm_logout, danger=True)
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
        btn_frame = Frame(parent, bg=Config.COLORS["primary_dark"])
        
        icon_label = Label(btn_frame, text=icon, font=("Segoe UI", 16),
                              bg=Config.COLORS["primary_dark"],
                              fg="white" if not danger else Config.COLORS["danger"])
        icon_label.pack(side="left", padx=(10, 10))
        
        text_label = Label(btn_frame, text=text, font=("Segoe UI", 11),
                              bg=Config.COLORS["primary_dark"],
                              fg="white" if not danger else Config.COLORS["danger"])
        text_label.pack(side="left")
        
        def on_enter(e):
            btn_frame.config(bg=Config.COLORS["primary"])
            icon_label.config(bg=Config.COLORS["primary"])
            text_label.config(bg=Config.COLORS["primary"])
        
        def on_leave(e):
            btn_frame.config(bg=Config.COLORS["primary_dark"])
            icon_label.config(bg=Config.COLORS["primary_dark"])
            text_label.config(bg=Config.COLORS["primary_dark"])
        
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
        navbar = Frame(parent, bg=Config.COLORS["white"], height=60)
        navbar.pack(fill="x")
        navbar.pack_propagate(False)
        
        self.page_title = Label(navbar, text="Dashboard", font=("Segoe UI", 20, "bold"),
                                    bg=Config.COLORS["white"], fg=Config.COLORS["text"])
        self.page_title.pack(side="left", padx=30, pady=10)
        
        controls_frame = Frame(navbar, bg=Config.COLORS["white"])
        controls_frame.pack(side="right", padx=20)
        
        self.datetime_label = Label(controls_frame, font=("Segoe UI", 10),
                                        bg=Config.COLORS["white"], fg=Config.COLORS["text_light"])
        self.datetime_label.pack(side="left", padx=15)
        self.update_datetime()
        
        notif_btn = Label(controls_frame, text="🔔", font=("Segoe UI", 16),
                             bg=Config.COLORS["white"], fg=Config.COLORS["text"], cursor="hand2")
        notif_btn.pack(side="left", padx=10)
        
        settings_btn = Label(controls_frame, text="⚙️", font=("Segoe UI", 16),
                                 bg=Config.COLORS["white"], fg=Config.COLORS["text"], cursor="hand2")
        settings_btn.pack(side="left", padx=10)
    
    def update_datetime(self):
        now = datetime.now()
        current_time = now.strftime("%B %d, %Y | %I:%M %p")
        self.datetime_label.config(text=current_time)
        self.root.after(1000, self.update_datetime)
    
    def create_main_content(self, parent):
        canvas = Canvas(parent, bg=Config.COLORS["bg"], highlightthickness=0)
        scrollbar = Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas, bg=Config.COLORS["bg"])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        welcome_frame = Frame(scrollable_frame, bg=Config.COLORS["primary"], height=120)
        welcome_frame.pack(fill="x", padx=20, pady=20, expand=True)
        welcome_frame.pack_propagate(False)
        
        Label(welcome_frame, text=f"Welcome back, {self.current_user['name']}! 👋",
                font=("Segoe UI", 18, "bold"), bg=Config.COLORS["primary"], fg="white"
        ).pack(anchor="w", padx=30, pady=(20, 5), expand=True)
        
        Label(welcome_frame, text="Here's what's happening with your dental practice today.",
                font=("Segoe UI", 11), bg=Config.COLORS["primary"], fg=Config.COLORS["primary_light"]
        ).pack(anchor="w", padx=30)
        
        appointment_count = self.db.get_today_appointments_count()
        patient_count = self.db.get_total_patients_count()
        pending_bills = self.db.get_pending_bills_count()
        low_stock = self.db.get_low_stock_items_count()
        
        stats_frame = Frame(scrollable_frame, bg=Config.COLORS["bg"])
        stats_frame.pack(fill="x", pady=20)
        
        stats_data = [
            {"title": "Today's Appointments", "value": str(appointment_count), "icon": "📅",
             "color": Config.COLORS["primary"], "change": "+0"},
            {"title": "Total Patients", "value": str(patient_count), "icon": "👥",
             "color": Config.COLORS["secondary"], "change": "+0"},
            {"title": "Pending Bills", "value": str(pending_bills), "icon": "💰",
             "color": Config.COLORS["info"], "change": "0"},
            {"title": "Inventory Alerts", "value": str(low_stock), "icon": "📦",
             "color": Config.COLORS["warning"], "change": "0"}
        ]
        
        for stats in stats_data:
            Styles.create_stats_card(stats_frame, stats)
        
        bottom_frame = Frame(scrollable_frame, bg=Config.COLORS["bg"])
        bottom_frame.pack(fill="both", padx=20, pady=10, expand=True)
        
        self.create_recent_activity_section(bottom_frame)
        self.create_upcoming_appointments_section(bottom_frame)
    
    def create_recent_activity_section(self, parent):
        activity_frame = Frame(parent, bg=Config.COLORS["white"], relief="solid", bd=1)
        activity_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        header_frame = Frame(activity_frame, bg=Config.COLORS["white"])
        header_frame.pack(fill="x", padx=15, pady=15)
        
        Label(header_frame, text="Recent Activity", font=("Segoe UI", 14, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(side="left")
        
        refresh_btn = Label(header_frame, text="🔄", font=("Segoe UI", 12),
                               bg=Config.COLORS["white"], fg=Config.COLORS["primary"],
                               cursor="hand2")
        refresh_btn.pack(side="right")
        refresh_btn.bind("<Button-1>", lambda e: self.refresh_activities(activity_frame))
        
        activities_container = Frame(activity_frame, bg=Config.COLORS["white"])
        activities_container.pack(fill="both", expand=True)
        
        self.display_activities(activities_container)
    
    def display_activities(self, container):
        for widget in container.winfo_children():
            widget.destroy()
        
        activities = self.db.get_recent_activities(5)
        
        if activities and len(activities) > 0:
            for i, activity in enumerate(activities):
                item_frame = Frame(container, bg=Config.COLORS["white"])
                item_frame.pack(fill="x", padx=15, pady=8)
                
                if activity.get("time"):
                    time_label = Label(item_frame, text=activity["time"], font=("Segoe UI", 9, "bold"),
                                          bg=Config.COLORS["white"], fg=Config.COLORS["primary"])
                    time_label.pack(anchor="w")
                
                if activity.get("action"):
                    action_label = Label(item_frame, text=activity["action"], font=("Segoe UI", 10),
                                            bg=Config.COLORS["white"], fg=Config.COLORS["text"])
                    action_label.pack(anchor="w")
                
                if activity.get("user"):
                    user_label = Label(item_frame, text=f"by {activity['user']}", font=("Segoe UI", 8),
                                          bg=Config.COLORS["white"], fg=Config.COLORS["text_light"])
                    user_label.pack(anchor="w")
                
                if i < len(activities) - 1:
                    Frame(container, bg=Config.COLORS["border"], height=1).pack(fill="x", padx=15)
        else:
            empty_label = Label(container, text="No recent activities found", font=("Segoe UI", 11),
                                   bg=Config.COLORS["white"], fg=Config.COLORS["text_light"])
            empty_label.pack(expand=True, pady=30)
    
    def refresh_activities(self, activity_frame):
        for widget in activity_frame.winfo_children():
            if isinstance(widget, Frame) and widget != activity_frame.winfo_children()[0]:
                widget.destroy()
        
        activities_container = Frame(activity_frame, bg=Config.COLORS["white"])
        activities_container.pack(fill="both", expand=True)
        self.display_activities(activities_container)
    
    def create_upcoming_appointments_section(self, parent):
        appointments_frame = Frame(parent, bg=Config.COLORS["white"], relief="solid", bd=1)
        appointments_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        header_frame = Frame(appointments_frame, bg=Config.COLORS["white"])
        header_frame.pack(fill="x", padx=15, pady=15)
        
        Label(header_frame, text="Upcoming Appointments", font=("Segoe UI", 14, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(side="left")
        
        view_all_btn = Label(header_frame, text="View All →", font=("Segoe UI", 9),
                                bg=Config.COLORS["white"], fg=Config.COLORS["primary"],
                                cursor="hand2")
        view_all_btn.pack(side="right")
        view_all_btn.bind("<Button-1>", lambda e: self.show_appointments())
        
        appointments_container = Frame(appointments_frame, bg=Config.COLORS["white"])
        appointments_container.pack(fill="both", expand=True)
        
        self.display_appointments(appointments_container)
    
    def display_appointments(self, container):
        for widget in container.winfo_children():
            widget.destroy()
        
        appointments = self.db.get_upcoming_appointments(5)
        
        if appointments and len(appointments) > 0:
            for i, appointment in enumerate(appointments):
                item_frame = Frame(container, bg=Config.COLORS["white"])
                item_frame.pack(fill="x", padx=15, pady=8)
                
                if appointment.get('appointment_date'):
                    if hasattr(appointment['appointment_date'], 'strftime'):
                        time_str = appointment['appointment_date'].strftime("%I:%M %p")
                    else:
                        time_str = str(appointment['appointment_date'])
                    
                    time_badge = Label(item_frame, text=time_str, font=("Segoe UI", 9, "bold"),
                                          bg=Config.COLORS["primary_light"], fg="white", padx=8, pady=3)
                    time_badge.pack(side="left", padx=(0, 10))
                
                details_frame = Frame(item_frame, bg=Config.COLORS["white"])
                details_frame.pack(side="left", fill="x", expand=True)
                
                if appointment.get('patient_name'):
                    status_text = ""
                    if appointment.get('status') == 'walk-in':
                        status_text = "🚶 Walk-in"
                    elif appointment.get('status') == 'scheduled':
                        status_text = "📅 Scheduled"
                    elif appointment.get('status') == 'completed':
                        status_text = "✓ Completed"
                    elif appointment.get('status') == 'cancelled':
                        status_text = "❌ Cancelled"
                    
                    if appointment.get('queue_number'):
                        status_text += f" (Queue #{appointment['queue_number']})"
                    
                    Label(details_frame, text=appointment['patient_name'], font=("Segoe UI", 11, "bold"),
                            bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(anchor="w")
                    
                    if status_text:
                        Label(details_frame, text=status_text, font=("Segoe UI", 9),
                                bg=Config.COLORS["white"], fg=Config.COLORS["text_light"]).pack(anchor="w")
                
                if appointment.get('status') not in ['completed', 'cancelled']:
                    action_frame = Frame(item_frame, bg=Config.COLORS["white"])
                    action_frame.pack(side="right")
                    
                    complete_btn = Label(action_frame, text="✓", font=("Segoe UI", 10),
                                            bg=Config.COLORS["success"], fg="white",
                                            padx=8, pady=2, cursor="hand2")
                    complete_btn.pack(side="left", padx=2)
                    
                    cancel_btn = Label(action_frame, text="✗", font=("Segoe UI", 10),
                                          bg=Config.COLORS["danger"], fg="white",
                                          padx=8, pady=2, cursor="hand2")
                    cancel_btn.pack(side="left", padx=2)
                
                if i < len(appointments) - 1:
                    Frame(container, bg=Config.COLORS["border"], height=1).pack(fill="x", padx=15)
        else:
            empty_frame = Frame(container, bg=Config.COLORS["white"])
            empty_frame.pack(expand=True, fill="both")
            
            Label(empty_frame, text="📅", font=("Segoe UI", 48),
                    bg=Config.COLORS["white"], fg=Config.COLORS["text_light"]).pack(pady=(30, 10))
            
            Label(empty_frame, text="No upcoming appointments", font=("Segoe UI", 12),
                    bg=Config.COLORS["white"], fg=Config.COLORS["text_light"]).pack()
            
            Label(empty_frame, text="Schedule a new appointment to get started", font=("Segoe UI", 10),
                    bg=Config.COLORS["white"], fg=Config.COLORS["text_light"]).pack()
    
    def confirm_logout(self):
        dialog = Toplevel(self.root)
        dialog.title("Confirm Logout")
        dialog.geometry("400x200")
        dialog.configure(bg=Config.COLORS["white"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + self.root.winfo_width()//2 - 200,
            self.root.winfo_rooty() + self.root.winfo_height()//2 - 100
        ))
        
        Label(dialog, text="🚪 Confirm Logout", font=("Segoe UI", 16, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["primary"]).pack(pady=20)
        
        Label(dialog, text="Are you sure you want to logout?\nAny unsaved changes will be lost.",
                font=("Segoe UI", 10), bg=Config.COLORS["white"], fg=Config.COLORS["text"],
                justify="center").pack(pady=10)
        
        btn_frame = Frame(dialog, bg=Config.COLORS["white"])
        btn_frame.pack(pady=20)
        
        Button(btn_frame, text="Logout", command=lambda: [dialog.destroy(), self.show_login()],
                 bg=Config.COLORS["danger"], fg="white", font=("Segoe UI", 10, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side="left", padx=10)
        
        Button(btn_frame, text="Cancel", command=dialog.destroy,
                 bg=Config.COLORS["white"], fg=Config.COLORS["text"], font=("Segoe UI", 10),
                 padx=20, pady=8, cursor="hand2").pack(side="left", padx=10)
    
    def show_login(self):
        from login_gui import LoginGUI
        login_gui = LoginGUI(self.root, self.db)
        login_gui.show()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_dashboard_overview(self):
        self.page_title.config(text="Dashboard")   
        self.clear_window()
        self.show()

    def show_appointments(self):
        from gui.appointment import AppointmentsGUI
        appointments_gui = AppointmentsGUI(self.root, self.db, self.current_user, self.show)
        appointments_gui.show()

    def show_patients(self):
        from gui.patient import PatientsGUI
        patients_gui = PatientsGUI(self.root, self.db, self.current_user, self.show)
        patients_gui.show()

    def show_billing(self):
        from gui.billing import BillingGUI
        billing_gui = BillingGUI(self.root, self.db, self.current_user, self.show)
        billing_gui.show()

    def show_inventory(self):
        from gui.inventory import InventoryGUI
        inventory_gui = InventoryGUI(self.root, self.db, self.current_user, self.show)
        inventory_gui.show()
        
    def show_reports(self):
        self.page_title.config(text="Reports")
        messagebox.showinfo("Reports", "Reports section - Coming soon!")
    
    def show_staff_management(self):
        self.page_title.config(text="Staff Management")
        messagebox.showinfo("Staff Management", "Staff management section - Coming soon!")
    
    def show_settings(self):
        self.page_title.config(text="Settings")
        messagebox.showinfo("Settings", "Settings section - Coming soon!")
    
    
    def show_communication(self):
        self.page_title.config(text="Patient Communication")
        messagebox.showinfo("Communication", "Communication section - Coming soon!")
    
    def show_treatments(self):
        self.page_title.config(text="Treatments")
        messagebox.showinfo("Treatments", "Treatments section - Coming soon!")
    
    def show_records(self):
        self.page_title.config(text="Medical Records")
        messagebox.showinfo("Medical Records", "Medical records section - Coming soon!")