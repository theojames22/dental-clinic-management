from tkinter import *
from tkinter import messagebox, ttk
from datetime import datetime
from databasepy import *

class AppointmentsGUI:
    def __init__(self, root, db, current_user, back_callback):
        self.root = root
        self.db = db
        self.current_user = current_user
        self.back_callback = back_callback
        self.selected_appointment = None
        
    def show(self):
        self.clear_window()
        self.root.configure(bg=Config.COLORS["bg"])
        
        main_container = Frame(self.root, bg=Config.COLORS["bg"])
        main_container.pack(fill="both", expand=True)
        
        header_frame = Frame(main_container, bg=Config.COLORS["white"], height=80)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        back_btn = Button(header_frame, text="← Back to Dashboard", font=("Segoe UI", 10),
                            bg=Config.COLORS["primary"], fg="white", padx=15, pady=8,
                            cursor="hand2", command=self.back_callback)
        back_btn.place(x=20, y=25)
        
        Label(header_frame, text="Appointments", font=("Segoe UI", 28, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(pady=20)
        
        content_frame = Frame(main_container, bg=Config.COLORS["bg"])
        content_frame.pack(fill="both", expand=True, padx=30, pady=20)
        
        toolbar_frame = Frame(content_frame, bg=Config.COLORS["white"], height=60)
        toolbar_frame.pack(fill="x", pady=(0, 15))
        toolbar_frame.pack_propagate(False)
        
        book_btn = Button(toolbar_frame, text="+ Book Appointment", font=("Segoe UI", 11, "bold"),
                            bg=Config.COLORS["primary"], fg="white", padx=20, pady=10,
                            cursor="hand2", command=self.open_book_appointment_dialog)
        book_btn.place(x=20, y=10)
        
        filter_frame = Frame(toolbar_frame, bg=Config.COLORS["white"])
        filter_frame.place(x=250, y=15)
        
        Label(filter_frame, text="Filter:", font=("Segoe UI", 10),
                bg=Config.COLORS["white"]).pack(side="left", padx=(0, 10))
        
        self.status_filter = ttk.Combobox(filter_frame, values=["All", "Confirmed", "Completed", "Pending", "Cancelled"],
                                          state="readonly", width=15, font=("Segoe UI", 10))
        self.status_filter.set("All")
        self.status_filter.pack(side="left")
        self.status_filter.bind("<<ComboboxSelected>>", lambda e: self.load_appointments())
        
        search_frame = Frame(toolbar_frame, bg=Config.COLORS["white"])
        search_frame.place(relx=1, x=-20, y=10, anchor="ne")
        
        self.search_var = StringVar()
        search_entry = Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 10),
                                width=25, relief="solid", bd=1)
        search_entry.pack(side="left", padx=(0, 10))
        search_entry.bind("<KeyRelease>", lambda e: self.search_appointments())
        
        search_btn = Button(search_frame, text="🔍 Search", command=self.search_appointments,
                               bg=Config.COLORS["secondary"], fg="white", padx=15, pady=5)
        search_btn.pack(side="left")
        
        table_frame = Frame(content_frame, bg=Config.COLORS["white"], relief="solid", bd=1)
        table_frame.pack(fill="both", expand=True)
        
        scrollbar_y = Scrollbar(table_frame)
        scrollbar_y.pack(side="right", fill="y")
        
        scrollbar_x = Scrollbar(table_frame, orient="horizontal")
        scrollbar_x.pack(side="bottom", fill="x")
        
        self.tree = ttk.Treeview(table_frame, yscrollcommand=scrollbar_y.set, 
                                  xscrollcommand=scrollbar_x.set, height=18)
        self.tree.pack(fill="both", expand=True)
        
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
        
        self.tree['columns'] = ("Date", "Patient", "Doctor", "Reason", "Status", "Action")
        self.tree.column("#0", width=0, stretch=False)
        self.tree.column("Date", width=180)
        self.tree.column("Patient", width=200)
        self.tree.column("Doctor", width=180)
        self.tree.column("Reason", width=250)
        self.tree.column("Status", width=120)
        self.tree.column("Action", width=100)
        
        self.tree.heading("Date", text="Date / Time")
        self.tree.heading("Patient", text="Patient")
        self.tree.heading("Doctor", text="Doctor")
        self.tree.heading("Reason", text="Reason")
        self.tree.heading("Status", text="Status")
        self.tree.heading("Action", text="Action")
        
        self.tree.tag_configure('confirmed', background='#d4edda')
        self.tree.tag_configure('completed', background='#cce5ff')
        self.tree.tag_configure('pending', background='#fff3cd')
        self.tree.tag_configure('cancelled', background='#f8d7da')
        
        self.load_appointments()
    
    def load_appointments(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        appointments = self.db.get_all_appointments_with_details()
        
        for apt in appointments:
            if hasattr(apt['appointment_date'], 'strftime'):
                date_str = apt['appointment_date'].strftime("%b %d, %Y %I:%M %p")
            else:
                date_str = str(apt['appointment_date'])
            
            doctor_name = apt.get('doctor_name', 'Dr. Smith')
            treatment_name = apt.get('treatment_name', 'Consultation')
            
            status_display = apt['status'].capitalize()
            status_tag = apt['status'].lower()
            
            action_btn = f"✏️ Edit"
            
            item = self.tree.insert("", "end", values=(
                date_str,
                apt['patient_name'],
                doctor_name,
                treatment_name,
                status_display,
                action_btn
            ), tags=(status_tag,))
            
            self.tree.set(item, "Action", action_btn)
        
        self.tree.bind("<ButtonRelease-1>", self.on_click)
    
    def on_click(self, event):
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            if column == "#6":
                item = self.tree.identify_row(event.y)
                if item:
                    values = self.tree.item(item)['values']
                    appointment_id = self.get_appointment_id_by_values(values)
                    if appointment_id:
                        self.open_edit_dialog(appointment_id)
    
    def get_appointment_id_by_values(self, values):
        appointments = self.db.get_all_appointments_with_details()
        for apt in appointments:
            if hasattr(apt['appointment_date'], 'strftime'):
                date_str = apt['appointment_date'].strftime("%b %d, %Y %I:%M %p")
            else:
                date_str = str(apt['appointment_date'])
            
            if (date_str == values[0] and 
                apt['patient_name'] == values[1]):
                return apt['appointment_id']
        return None
    
    def search_appointments(self):
        search_term = self.search_var.get().lower()
        if not search_term:
            self.load_appointments()
            return
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        appointments = self.db.search_appointments(search_term)
        
        for apt in appointments:
            if hasattr(apt['appointment_date'], 'strftime'):
                date_str = apt['appointment_date'].strftime("%b %d, %Y %I:%M %p")
            else:
                date_str = str(apt['appointment_date'])
            
            status_display = apt['status'].capitalize()
            status_tag = apt['status'].lower()
            
            self.tree.insert("", "end", values=(
                date_str,
                apt['patient_name'],
                apt.get('doctor_name', 'Dr. Smith'),
                apt.get('treatment_name', 'Consultation'),
                status_display,
                "✏️ Edit"
            ), tags=(status_tag,))
    
    def open_book_appointment_dialog(self):
        dialog = Toplevel(self.root)
        dialog.title("Book Appointment")
        dialog.geometry("500x500")
        dialog.configure(bg=Config.COLORS["white"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + self.root.winfo_width()//2 - 250,
            self.root.winfo_rooty() + self.root.winfo_height()//2 - 250
        ))
        
        Label(dialog, text="Book New Appointment", font=("Segoe UI", 20, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["primary"]).pack(pady=20)
        
        form_frame = Frame(dialog, bg=Config.COLORS["white"])
        form_frame.pack(padx=40, pady=10, fill="both", expand=True)
        
        Label(form_frame, text="Patient:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        
        patients = self.db.get_all_patients()
        patient_names = [p['patient_name'] for p in patients]
        patient_var = StringVar()
        patient_combo = ttk.Combobox(form_frame, textvariable=patient_var, values=patient_names,
                                      font=("Segoe UI", 10), state="readonly")
        patient_combo.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Doctor:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        
        doctors = self.db.get_all_doctors()
        doctor_names = [d['staff_name'] for d in doctors]
        doctor_var = StringVar()
        doctor_combo = ttk.Combobox(form_frame, textvariable=doctor_var, values=doctor_names,
                                     font=("Segoe UI", 10), state="readonly")
        doctor_combo.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Date:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        date_var = StringVar()
        date_entry = Entry(form_frame, textvariable=date_var, font=("Segoe UI", 10))
        date_entry.pack(fill="x", pady=(0, 15))
        Label(form_frame, text="(YYYY-MM-DD)", font=("Segoe UI", 9),
                bg=Config.COLORS["white"], fg="gray").pack(anchor="w", pady=(0, 10))
        
        Label(form_frame, text="Time:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        time_var = StringVar()
        time_entry = Entry(form_frame, textvariable=time_var, font=("Segoe UI", 10))
        time_entry.pack(fill="x", pady=(0, 15))
        Label(form_frame, text="(HH:MM:SS)", font=("Segoe UI", 9),
                bg=Config.COLORS["white"], fg="gray").pack(anchor="w", pady=(0, 10))
        
        Label(form_frame, text="Treatment:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        
        treatments = self.db.get_treatment_types()
        treatment_names = [t['treatment_name'] for t in treatments]
        treatment_var = StringVar()
        treatment_combo = ttk.Combobox(form_frame, textvariable=treatment_var, values=treatment_names,
                                        font=("Segoe UI", 10), state="readonly")
        treatment_combo.pack(fill="x", pady=(0, 15))
        
        is_walkin_var = BooleanVar()
        walkin_cb = Checkbutton(form_frame, text="Walk-in Patient", variable=is_walkin_var,
                                    bg=Config.COLORS["white"], font=("Segoe UI", 10))
        walkin_cb.pack(anchor="w", pady=(0, 20))
        
        def save_appointment():
            patient_name = patient_var.get()
            doctor_name = doctor_var.get()
            appointment_date = f"{date_var.get()} {time_var.get()}"
            treatment_name = treatment_var.get()
            is_walkin = is_walkin_var.get()
            
            if not all([patient_name, doctor_name, date_var.get(), time_var.get()]):
                messagebox.showerror("Error", "Please fill in all required fields")
                return
            
            patient_id = None
            for p in patients:
                if p['patient_name'] == patient_name:
                    patient_id = p['patient_id']
                    break
            
            doctor_id = None
            for d in doctors:
                if d['staff_name'] == doctor_name:
                    doctor_id = d['staff_id']
                    break
            
            result = self.db.create_appointment(patient_id, appointment_date, is_walkin, treatment_name)
            
            if result:
                messagebox.showinfo("Success", "Appointment booked successfully!")
                dialog.destroy()
                self.load_appointments()
            else:
                messagebox.showerror("Error", "Failed to book appointment")
        
        btn_frame = Frame(dialog, bg=Config.COLORS["white"])
        btn_frame.pack(pady=20)
        
        Button(btn_frame, text="Book Appointment", command=save_appointment,
                 bg=Config.COLORS["primary"], fg="white", font=("Segoe UI", 11, "bold"),
                 padx=30, pady=10, cursor="hand2").pack()
    
    def open_edit_dialog(self, appointment_id):
        appointment = self.db.get_appointment_details(appointment_id)
        if not appointment:
            return
        
        dialog = Toplevel(self.root)
        dialog.title("Edit Appointment")
        dialog.geometry("500x550")
        dialog.configure(bg=Config.COLORS["white"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + self.root.winfo_width()//2 - 250,
            self.root.winfo_rooty() + self.root.winfo_height()//2 - 275
        ))
        
        Label(dialog, text="Edit Appointment", font=("Segoe UI", 20, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["primary"]).pack(pady=20)
        
        form_frame = Frame(dialog, bg=Config.COLORS["white"])
        form_frame.pack(padx=40, pady=10, fill="both", expand=True)
        
        Label(form_frame, text="Patient:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        
        patients = self.db.get_all_patients()
        patient_names = [p['patient_name'] for p in patients]
        patient_var = StringVar(value=appointment['patient_name'])
        patient_combo = ttk.Combobox(form_frame, textvariable=patient_var, values=patient_names,
                                      font=("Segoe UI", 10), state="readonly")
        patient_combo.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Status:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        status_var = StringVar(value=appointment['status'].capitalize())
        status_combo = ttk.Combobox(form_frame, textvariable=status_var,
                                     values=["Scheduled", "Completed", "Cancelled", "Walk-in"],
                                     font=("Segoe UI", 10), state="readonly")
        status_combo.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Date:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        
        if hasattr(appointment['appointment_date'], 'strftime'):
            date_value = appointment['appointment_date'].strftime("%Y-%m-%d")
            time_value = appointment['appointment_date'].strftime("%H:%M:%S")
        else:
            date_value = str(appointment['appointment_date'])[:10]
            time_value = str(appointment['appointment_date'])[11:19]
        
        date_var = StringVar(value=date_value)
        date_entry = Entry(form_frame, textvariable=date_var, font=("Segoe UI", 10))
        date_entry.pack(fill="x", pady=(0, 10))
        
        Label(form_frame, text="Time:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        time_var = StringVar(value=time_value)
        time_entry = Entry(form_frame, textvariable=time_var, font=("Segoe UI", 10))
        time_entry.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Queue Number:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        queue_var = StringVar(value=appointment.get('queue_number', 'Not assigned'))
        queue_entry = Entry(form_frame, textvariable=queue_var, font=("Segoe UI", 10), state="readonly")
        queue_entry.pack(fill="x", pady=(0, 15))
        
        def update_appointment():
            patient_name = patient_var.get()
            status = status_var.get().lower()
            appointment_date = f"{date_var.get()} {time_var.get()}"
            
            if not all([patient_name, date_var.get(), time_var.get()]):
                messagebox.showerror("Error", "Please fill in all required fields")
                return
            
            patient_id = None
            for p in patients:
                if p['patient_name'] == patient_name:
                    patient_id = p['patient_id']
                    break
            
            result = self.db.update_appointment(appointment_id, patient_id, appointment_date, status)
            
            if result:
                messagebox.showinfo("Success", "Appointment updated successfully!")
                dialog.destroy()
                self.load_appointments()
            else:
                messagebox.showerror("Error", "Failed to update appointment")
        
        def delete_appointment():
            if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this appointment?"):
                result = self.db.delete_appointment(appointment_id)
                if result:
                    messagebox.showinfo("Success", "Appointment deleted successfully!")
                    dialog.destroy()
                    self.load_appointments()
                else:
                    messagebox.showerror("Error", "Failed to delete appointment")
        
        btn_frame = Frame(dialog, bg=Config.COLORS["white"])
        btn_frame.pack(pady=20)
        
        Button(btn_frame, text="Update Appointment", command=update_appointment,
                 bg=Config.COLORS["primary"], fg="white", font=("Segoe UI", 11, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side="left", padx=10)
        
        Button(btn_frame, text="Delete Appointment", command=delete_appointment,
                 bg=Config.COLORS["danger"], fg="white", font=("Segoe UI", 11, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side="left", padx=10)
        
        Button(btn_frame, text="Cancel", command=dialog.destroy,
                 bg=Config.COLORS["secondary"], fg="white", font=("Segoe UI", 11, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side="left", padx=10)
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()