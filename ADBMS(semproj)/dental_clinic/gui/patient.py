from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime
from databasepy import Config

class PatientsGUI:
    def __init__(self, root, db, current_user, back_callback):
        self.root = root
        self.db = db
        self.current_user = current_user
        self.back_callback = back_callback
        self.selected_patient = None
        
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
        
        Label(header_frame, text="Patient Management", font=("Segoe UI", 28, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(pady=20)
        
        # Main content with left and right panels
        content = Frame(main_container, bg=Config.COLORS["bg"])
        content.pack(fill="both", expand=True, padx=30, pady=20)
        
        # LEFT PANEL - Add/Edit Patient Form
        left = Frame(content, bg=Config.COLORS["white"], width=480, relief="solid", bd=1)
        left.pack(side="left", fill="y", padx=(0, 15), pady=8)
        left.pack_propagate(False)
        
        Label(left, text="Add Patient", font=("Segoe UI", 18, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["primary"]).pack(pady=15)
        
        # Form fields
        self.patient_entries = {}
        
        # Full Name
        Label(left, text="Full Name:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", padx=12, pady=(6, 0))
        e_name = Entry(left, font=("Segoe UI", 10), width=420)
        e_name.pack(padx=12, pady=4)
        self.patient_entries["Full Name"] = e_name
        
        # Species (Dental specific)
        Label(left, text="Patient Type:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", padx=12, pady=(6, 0))
        self.type_cb = ttk.Combobox(left, values=["Adult", "Child", "Senior", "Special Needs"], width=417)
        self.type_cb.pack(padx=12, pady=4)
        self.type_cb.set("Adult")
        self.patient_entries["Patient Type"] = self.type_cb
        
        # Gender
        Label(left, text="Gender:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", padx=12, pady=(6, 0))
        self.gender_cb = ttk.Combobox(left, values=["Male", "Female", "Other"], width=417)
        self.gender_cb.pack(padx=12, pady=4)
        self.gender_cb.set("Male")
        self.patient_entries["Gender"] = self.gender_cb
        
        # Age/Date of Birth
        Label(left, text="Date of Birth:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", padx=12, pady=(6, 0))
        e_dob = Entry(left, font=("Segoe UI", 10), width=420)
        e_dob.pack(padx=12, pady=4)
        self.patient_entries["Date of Birth"] = e_dob
        
        # Contact Number
        Label(left, text="Contact Number:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", padx=12, pady=(6, 0))
        e_contact = Entry(left, font=("Segoe UI", 10), width=420)
        e_contact.pack(padx=12, pady=4)
        self.patient_entries["Contact"] = e_contact
        
        # Email Address
        Label(left, text="Email Address:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", padx=12, pady=(6, 0))
        e_email = Entry(left, font=("Segoe UI", 10), width=420)
        e_email.pack(padx=12, pady=4)
        self.patient_entries["Email"] = e_email
        
        # Address
        Label(left, text="Address:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", padx=12, pady=(6, 0))
        e_address = Entry(left, font=("Segoe UI", 10), width=420)
        e_address.pack(padx=12, pady=4)
        self.patient_entries["Address"] = e_address
        
        # Medical History
        Label(left, text="Medical History:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", padx=12, pady=(6, 0))
        self.history_text = Text(left, height=5, font=("Segoe UI", 10), width=50)
        self.history_text.pack(padx=12, pady=4)
        
        Button(left, text="Save Patient", command=self.save_patient,
               bg=Config.COLORS["primary"], fg="white", font=("Segoe UI", 11, "bold"),
               padx=20, pady=10, cursor="hand2").pack(pady=15)
        
        # RIGHT PANEL - Patient List
        right = Frame(content, bg=Config.COLORS["white"], relief="solid", bd=1)
        right.pack(side="right", fill="both", expand=True, padx=(0, 0), pady=8)
        
        Label(right, text="Registered Patients", font=("Segoe UI", 18, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["primary"]).pack(pady=15)
        
        # Search Bar
        search_frame = Frame(right, bg=Config.COLORS["white"])
        search_frame.pack(fill="x", padx=12, pady=(0, 10))
        
        self.search_var = StringVar()
        search_entry = Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 10),
                                width=30, relief="solid", bd=1)
        search_entry.pack(side="left", padx=(0, 10))
        search_entry.bind("<KeyRelease>", lambda e: self.search_patients())
        
        search_btn = Button(search_frame, text="🔍 Search", command=self.search_patients,
                               bg=Config.COLORS["secondary"], fg="white", padx=15, pady=5)
        search_btn.pack(side="left")
        
        # Treeview with scrollbars
        tree_frame = Frame(right, bg=Config.COLORS["white"])
        tree_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        
        scrollbar_y = Scrollbar(tree_frame)
        scrollbar_y.pack(side="right", fill="y")
        
        scrollbar_x = Scrollbar(tree_frame, orient="horizontal")
        scrollbar_x.pack(side="bottom", fill="x")
        
        self.tree = ttk.Treeview(tree_frame, yscrollcommand=scrollbar_y.set, 
                                  xscrollcommand=scrollbar_x.set, height=18)
        self.tree.pack(fill="both", expand=True)
        
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
        
        self.tree['columns'] = ("ID", "Name", "Contact", "Registration Date", "Last Visit", "Total Visits", "Action")
        self.tree.column("#0", width=0, stretch=False)
        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Name", width=200)
        self.tree.column("Contact", width=150)
        self.tree.column("Registration Date", width=120)
        self.tree.column("Last Visit", width=120)
        self.tree.column("Total Visits", width=100, anchor="center")
        self.tree.column("Action", width=100)
        
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Patient Name")
        self.tree.heading("Contact", text="Contact")
        self.tree.heading("Registration Date", text="Registration Date")
        self.tree.heading("Last Visit", text="Last Visit")
        self.tree.heading("Total Visits", text="Total Visits")
        self.tree.heading("Action", text="Action")
        
        self.load_patients()
        self.tree.bind("<ButtonRelease-1>", self.on_tree_click)
    
    def load_patients(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        patients = self.db.get_all_patients_with_stats()
        
        for patient in patients:
            reg_date = patient['registration_date']
            if hasattr(reg_date, 'strftime'):
                reg_date_str = reg_date.strftime("%b %d, %Y")
            else:
                reg_date_str = str(reg_date)[:10]
            
            last_visit = patient.get('last_visit')
            if last_visit and hasattr(last_visit, 'strftime'):
                last_visit_str = last_visit.strftime("%b %d, %Y")
            else:
                last_visit_str = "No visits"
            
            self.tree.insert("", "end", values=(
                patient['patient_id'],
                patient['patient_name'],
                patient.get('contact', '-'),
                reg_date_str,
                last_visit_str,
                patient.get('total_visits', 0),
                "✏️ Edit | 🗑️ Delete"
            ))
    
    def search_patients(self):
        search_term = self.search_var.get().strip()
        if not search_term:
            self.load_patients()
            return
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        patients = self.db.search_patients(search_term)
        
        for patient in patients:
            reg_date = patient['registration_date']
            if hasattr(reg_date, 'strftime'):
                reg_date_str = reg_date.strftime("%b %d, %Y")
            else:
                reg_date_str = str(reg_date)[:10]
            
            total_visits = self.db.get_patient_visit_count(patient['patient_id'])
            
            self.tree.insert("", "end", values=(
                patient['patient_id'],
                patient['patient_name'],
                patient.get('contact', '-'),
                reg_date_str,
                "N/A",
                total_visits,
                "✏️ Edit | 🗑️ Delete"
            ))
    
    def on_tree_click(self, event):
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            if column == "#7":  # Action column
                item = self.tree.identify_row(event.y)
                if item:
                    values = self.tree.item(item)['values']
                    patient_id = values[0]
                    
                    popup = Menu(self.root, tearoff=0)
                    popup.add_command(label="Edit Patient", command=lambda: self.open_edit_dialog(patient_id))
                    popup.add_separator()
                    popup.add_command(label="Delete Patient", command=lambda: self.delete_patient(patient_id))
                    
                    popup.post(event.x_root, event.y_root)
    
    def save_patient(self):
        data = {}
        for k, widget in self.patient_entries.items():
            try:
                data[k] = widget.get().strip()
            except:
                data[k] = ""
        
        medical_history = self.history_text.get("1.0", END).strip()
        
        if not data["Full Name"]:
            messagebox.showerror("Error", "Patient name is required")
            return
        
        result = self.db.add_patient(
            data["Full Name"],
            data.get("Contact", ""),
            data.get("Email", ""),
            data.get("Address", ""),
            medical_history,
            data.get("Date of Birth", "")
        )
        
        if result:
            messagebox.showinfo("Success", "Patient saved successfully!")
            
            # Clear fields
            for widget in self.patient_entries.values():
                try:
                    widget.delete(0, "end")
                except:
                    widget.set("")
            self.history_text.delete("1.0", END)
            
            self.type_cb.set("Adult")
            self.gender_cb.set("Male")
            
            self.load_patients()
        else:
            messagebox.showerror("Error", "Failed to save patient")
    
    def open_edit_dialog(self, patient_id):
        patient = self.db.get_patient_details(patient_id)
        if not patient:
            return
        
        dialog = Toplevel(self.root)
        dialog.title("Edit Patient")
        dialog.geometry("500x600")
        dialog.configure(bg=Config.COLORS["white"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + self.root.winfo_width()//2 - 250,
            self.root.winfo_rooty() + self.root.winfo_height()//2 - 300
        ))
        
        Label(dialog, text="Edit Patient", font=("Segoe UI", 20, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["primary"]).pack(pady=20)
        
        form_frame = Frame(dialog, bg=Config.COLORS["white"])
        form_frame.pack(padx=40, pady=10, fill="both", expand=True)
        
        Label(form_frame, text="Full Name:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        name_var = StringVar(value=patient['patient_name'])
        name_entry = Entry(form_frame, textvariable=name_var, font=("Segoe UI", 10))
        name_entry.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Contact Number:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        contact_var = StringVar(value=patient.get('contact', ''))
        contact_entry = Entry(form_frame, textvariable=contact_var, font=("Segoe UI", 10))
        contact_entry.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Email Address:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        email_var = StringVar(value=patient.get('email', ''))
        email_entry = Entry(form_frame, textvariable=email_var, font=("Segoe UI", 10))
        email_entry.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Address:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        address_var = StringVar(value=patient.get('address', ''))
        address_entry = Entry(form_frame, textvariable=address_var, font=("Segoe UI", 10))
        address_entry.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Medical History:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        
        history_text = Text(form_frame, height=5, font=("Segoe UI", 10))
        history_text.insert("1.0", patient.get('medical_history', ''))
        history_text.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Date of Birth:", font=("Segoe UI", 11, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        dob_var = StringVar(value=patient.get('date_of_birth', ''))
        dob_entry = Entry(form_frame, textvariable=dob_var, font=("Segoe UI", 10))
        dob_entry.pack(fill="x", pady=(0, 15))
        
        def update_patient():
            name = name_var.get().strip()
            contact = contact_var.get().strip()
            email = email_var.get().strip()
            address = address_var.get().strip()
            medical_history = history_text.get("1.0", END).strip()
            dob = dob_var.get().strip()
            
            if not name:
                messagebox.showerror("Error", "Patient name is required")
                return
            
            result = self.db.update_patient_full(patient_id, name, contact, email, address, medical_history, dob)
            
            if result:
                messagebox.showinfo("Success", "Patient updated successfully!")
                dialog.destroy()
                self.load_patients()
            else:
                messagebox.showerror("Error", "Failed to update patient")
        
        btn_frame = Frame(dialog, bg=Config.COLORS["white"])
        btn_frame.pack(pady=20)
        
        Button(btn_frame, text="Update Patient", command=update_patient,
                 bg=Config.COLORS["primary"], fg="white", font=("Segoe UI", 11, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side="left", padx=10)
        
        Button(btn_frame, text="Cancel", command=dialog.destroy,
                 bg=Config.COLORS["secondary"], fg="white", font=("Segoe UI", 11, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side="left", padx=10)
    
    def delete_patient(self, patient_id):
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this patient?\nThis will also delete all associated appointments and billing records."):
            result = self.db.delete_patient(patient_id)
            if result:
                messagebox.showinfo("Success", "Patient deleted successfully!")
                self.load_patients()
            else:
                messagebox.showerror("Error", "Failed to delete patient")
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()