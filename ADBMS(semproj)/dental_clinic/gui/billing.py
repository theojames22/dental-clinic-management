from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime
from databasepy import *

class BillingGUI:
    def __init__(self, root, db, current_user, back_callback):
        self.root = root
        self.db = db
        self.current_user = current_user
        self.back_callback = back_callback
        
    def show(self):
        self.clear_window()
        self.root.configure(bg=Config.COLORS["bg"])
        
        main_container = Frame(self.root, bg=Config.COLORS["bg"])
        main_container.pack(fill="both", expand=True)
        
        header_frame = Frame(main_container, bg=Config.COLORS["white"], height=70)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        back_btn = Button(header_frame, text="← Back to Dashboard", font=("Segoe UI", 10),
                            bg=Config.COLORS["primary"], fg="white", padx=15, pady=8,
                            cursor="hand2", command=self.back_callback)
        back_btn.pack(side="left", padx=20, pady=15)
        
        Label(header_frame, text="Billing Management", font=("Segoe UI", 24, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(side="left", padx=20)
        
        content_frame = Frame(main_container, bg=Config.COLORS["bg"])
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        left_panel = Frame(content_frame, bg=Config.COLORS["white"], relief="solid", bd=1)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        right_panel = Frame(content_frame, bg=Config.COLORS["white"], relief="solid", bd=1, width=400)
        right_panel.pack(side="right", fill="y", padx=(10, 0))
        right_panel.pack_propagate(False)
        
        self.create_billing_list(left_panel)
        self.create_billing_form(right_panel)
    
    def create_billing_list(self, parent):
        Label(parent, text="All Bills", font=("Segoe UI", 16, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(anchor="w", padx=15, pady=15)
        
        filter_frame = Frame(parent, bg=Config.COLORS["white"])
        filter_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        Label(filter_frame, text="Filter by status:", font=("Segoe UI", 10),
                bg=Config.COLORS["white"]).pack(side="left", padx=(0, 10))
        
        self.status_filter = ttk.Combobox(filter_frame, values=["All", "Pending", "Paid", "Partial"],
                                          state="readonly", width=15)
        self.status_filter.set("All")
        self.status_filter.pack(side="left")
        self.status_filter.bind("<<ComboboxSelected>>", lambda e: self.load_bills())
        
        refresh_btn = Button(filter_frame, text="🔄 Refresh", command=self.load_bills,
                                bg=Config.COLORS["primary"], fg="white", padx=10, pady=5)
        refresh_btn.pack(side="right")
        
        tree_frame = Frame(parent, bg=Config.COLORS["white"])
        tree_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        scrollbar = Scrollbar(tree_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.tree = ttk.Treeview(tree_frame, yscrollcommand=scrollbar.set, height=20)
        self.tree.pack(fill="both", expand=True)
        scrollbar.config(command=self.tree.yview)
        
        self.tree['columns'] = ("ID", "Patient", "Amount", "Status", "Payment Date")
        self.tree.column("#0", width=0, stretch=False)
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Patient", width=200)
        self.tree.column("Amount", width=100, anchor="center")
        self.tree.column("Status", width=100)
        self.tree.column("Payment Date", width=120)
        
        self.tree.heading("ID", text="ID")
        self.tree.heading("Patient", text="Patient Name")
        self.tree.heading("Amount", text="Amount")
        self.tree.heading("Status", text="Status")
        self.tree.heading("Payment Date", text="Payment Date")
        
        self.tree.bind("<<TreeviewSelect>>", self.on_bill_select)
        
        self.load_bills()
    
    def load_bills(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        status_filter = self.status_filter.get()
        if status_filter == "All":
            bills = self.db.get_all_bills()
        else:
            bills = self.db.get_bills_by_status(status_filter)
        
        for bill in bills:
            payment_date = bill.get('payment_date')
            if payment_date and hasattr(payment_date, 'strftime'):
                payment_date_str = payment_date.strftime("%Y-%m-%d")
            else:
                payment_date_str = '-'
            
            status_display = {
                'Pending': '⏳ Pending',
                'Paid': '✓ Paid',
                'Partial': '💰 Partial'
            }.get(bill['status'], bill['status'])
            
            self.tree.insert("", "end", values=(
                bill['bill_id'],
                bill['patient_name'],
                f"${bill['amount']:.2f}",
                status_display,
                payment_date_str
            ))
    
    def on_bill_select(self, event):
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            self.selected_bill_id = item['values'][0]
            self.load_bill_details(self.selected_bill_id)
    
    def load_bill_details(self, bill_id):
        details = self.db.get_bill_details(bill_id)
        if details:
            self.patient_name_var.set(details['patient_name'])
            self.amount_var.set(f"${details['amount']:.2f}")
            self.status_var.set(details['status'])
            
            if details.get('payment_date') and hasattr(details['payment_date'], 'strftime'):
                self.payment_date_var.set(details['payment_date'].strftime("%Y-%m-%d %H:%M"))
            else:
                self.payment_date_var.set('Not paid yet')
            
            treatments = self.db.get_treatments_for_bill(bill_id)
            self.update_treatments_list(treatments)
    
    def update_treatments_list(self, treatments):
        self.treatments_listbox.delete(0, END)
        total = 0
        for t in treatments:
            self.treatments_listbox.insert(END, f"{t['treatment_name']} - ${t['cost']:.2f}")
            total += t['cost']
        self.total_amount_var.set(f"Total: ${total:.2f}")
    
    def create_billing_form(self, parent):
        Label(parent, text="Bill Details", font=("Segoe UI", 16, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(anchor="w", padx=15, pady=15)
        
        form_frame = Frame(parent, bg=Config.COLORS["white"])
        form_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        Label(form_frame, text="Patient Name:", font=("Segoe UI", 10, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        self.patient_name_var = StringVar()
        Entry(form_frame, textvariable=self.patient_name_var, font=("Segoe UI", 10),
                state="readonly").pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Amount:", font=("Segoe UI", 10, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        self.amount_var = StringVar()
        Entry(form_frame, textvariable=self.amount_var, font=("Segoe UI", 10),
                state="readonly").pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Status:", font=("Segoe UI", 10, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        self.status_var = StringVar()
        status_combo = ttk.Combobox(form_frame, textvariable=self.status_var,
                                    values=["Pending", "Paid", "Partial"], state="readonly")
        status_combo.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Payment Date:", font=("Segoe UI", 10, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        self.payment_date_var = StringVar()
        Entry(form_frame, textvariable=self.payment_date_var, font=("Segoe UI", 10),
                state="readonly").pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Treatments:", font=("Segoe UI", 10, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        
        self.treatments_listbox = Listbox(form_frame, height=8)
        self.treatments_listbox.pack(fill="x", pady=(0, 10))
        
        self.total_amount_var = StringVar(value="Total: $0.00")
        Label(form_frame, textvariable=self.total_amount_var, font=("Segoe UI", 12, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["primary"]).pack(anchor="w", pady=(0, 15))
        
        btn_frame = Frame(form_frame, bg=Config.COLORS["white"])
        btn_frame.pack(fill="x", pady=10)
        
        pay_btn = Button(btn_frame, text="Process Payment", font=("Segoe UI", 10, "bold"),
                            bg=Config.COLORS["success"], fg="white", padx=15, pady=8,
                            cursor="hand2", command=self.process_payment)
        pay_btn.pack(fill="x", pady=5)
        
        if self.current_user['role'] == 'admin':
            void_btn = Button(btn_frame, text="Void Bill", font=("Segoe UI", 10, "bold"),
                                 bg=Config.COLORS["danger"], fg="white", padx=15, pady=8,
                                 cursor="hand2", command=self.void_bill)
            void_btn.pack(fill="x", pady=5)
    
    def process_payment(self):
        if not hasattr(self, 'selected_bill_id'):
            messagebox.showwarning("No Selection", "Please select a bill first")
            return
        
        new_status = self.status_var.get()
        
        if new_status == "Paid":
            result = self.db.process_payment(self.selected_bill_id)
            if result:
                messagebox.showinfo("Success", "Payment processed successfully")
                self.load_bills()
                self.load_bill_details(self.selected_bill_id)
            else:
                messagebox.showerror("Error", "Failed to process payment")
        else:
            result = self.db.update_bill_status(self.selected_bill_id, new_status)
            if result:
                messagebox.showinfo("Success", f"Bill status updated to {new_status}")
                self.load_bills()
            else:
                messagebox.showerror("Error", "Failed to update bill status")
    
    def void_bill(self):
        if not hasattr(self, 'selected_bill_id'):
            messagebox.showwarning("No Selection", "Please select a bill first")
            return
        
        if messagebox.askyesno("Confirm Void", "Are you sure you want to void this bill?\nThis action cannot be undone."):
            result = self.db.void_bill(self.selected_bill_id)
            if result:
                messagebox.showinfo("Success", "Bill voided successfully")
                self.load_bills()
            else:
                messagebox.showerror("Error", "Failed to void bill")
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()