from tkinter import *
from tkinter import ttk, messagebox
from databasepy import Config

class InventoryGUI:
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
        
        Label(header_frame, text="Inventory Management", font=("Segoe UI", 24, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(side="left", padx=20)
        
        content_frame = Frame(main_container, bg=Config.COLORS["bg"])
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        left_panel = Frame(content_frame, bg=Config.COLORS["white"], relief="solid", bd=1)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        right_panel = Frame(content_frame, bg=Config.COLORS["white"], relief="solid", bd=1, width=350)
        right_panel.pack(side="right", fill="y", padx=(10, 0))
        right_panel.pack_propagate(False)
        
        self.create_inventory_list(left_panel)
        self.create_inventory_form(right_panel)
    
    def create_inventory_list(self, parent):
        Label(parent, text="Inventory Items", font=("Segoe UI", 16, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(anchor="w", padx=15, pady=15)
        
        filter_frame = Frame(parent, bg=Config.COLORS["white"])
        filter_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        Label(filter_frame, text="Show alerts only:", font=("Segoe UI", 10),
                bg=Config.COLORS["white"]).pack(side="left", padx=(0, 10))
        
        self.alert_filter = BooleanVar()
        alert_cb = Checkbutton(filter_frame, variable=self.alert_filter,
                                  command=self.load_inventory,
                                  bg=Config.COLORS["white"])
        alert_cb.pack(side="left")
        
        refresh_btn = Button(filter_frame, text="🔄 Refresh", command=self.load_inventory,
                                bg=Config.COLORS["primary"], fg="white", padx=10, pady=5)
        refresh_btn.pack(side="right")
        
        tree_frame = Frame(parent, bg=Config.COLORS["white"])
        tree_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        scrollbar = Scrollbar(tree_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.tree = ttk.Treeview(tree_frame, yscrollcommand=scrollbar.set, height=20)
        self.tree.pack(fill="both", expand=True)
        scrollbar.config(command=self.tree.yview)
        
        self.tree['columns'] = ("ID", "Item Name", "Quantity", "Price", "Reorder Level", "Status")
        self.tree.column("#0", width=0, stretch=False)
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Item Name", width=200)
        self.tree.column("Quantity", width=100, anchor="center")
        self.tree.column("Price", width=100, anchor="center")
        self.tree.column("Reorder Level", width=100, anchor="center")
        self.tree.column("Status", width=100)
        
        self.tree.heading("ID", text="ID")
        self.tree.heading("Item Name", text="Item Name")
        self.tree.heading("Quantity", text="Quantity")
        self.tree.heading("Price", text="Price")
        self.tree.heading("Reorder Level", text="Reorder Level")
        self.tree.heading("Status", text="Status")
        
        self.tree.bind("<<TreeviewSelect>>", self.on_item_select)
        
        self.load_inventory()
    
    def load_inventory(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if self.alert_filter.get():
            items = self.db.get_low_stock_items()
        else:
            items = self.db.get_all_inventory()
        
        for item in items:
            if item['quantity'] <= item['reorder_level']:
                status = "⚠️ Low Stock"
            elif item['quantity'] == 0:
                status = "❌ Out of Stock"
            else:
                status = "✓ In Stock"
            
            self.tree.insert("", "end", values=(
                item['item_id'],
                item['item_name'],
                item['quantity'],
                f"${item['price']:.2f}",
                item['reorder_level'],
                status
            ))
    
    def on_item_select(self, event):
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            self.selected_item_id = item['values'][0]
            self.load_item_details(self.selected_item_id)
    
    def load_item_details(self, item_id):
        details = self.db.get_inventory_item(item_id)
        if details:
            self.item_name_var.set(details['item_name'])
            self.quantity_var.set(str(details['quantity']))
            self.price_var.set(f"{details['price']:.2f}")
            self.reorder_level_var.set(str(details['reorder_level']))
    
    def create_inventory_form(self, parent):
        Label(parent, text="Item Details", font=("Segoe UI", 16, "bold"),
                bg=Config.COLORS["white"], fg=Config.COLORS["text"]).pack(anchor="w", padx=15, pady=15)
        
        form_frame = Frame(parent, bg=Config.COLORS["white"])
        form_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        Label(form_frame, text="Item Name:", font=("Segoe UI", 10, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        self.item_name_var = StringVar()
        name_entry = Entry(form_frame, textvariable=self.item_name_var, font=("Segoe UI", 10))
        name_entry.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Quantity:", font=("Segoe UI", 10, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        self.quantity_var = StringVar()
        quantity_entry = Entry(form_frame, textvariable=self.quantity_var, font=("Segoe UI", 10))
        quantity_entry.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Price:", font=("Segoe UI", 10, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        self.price_var = StringVar()
        price_entry = Entry(form_frame, textvariable=self.price_var, font=("Segoe UI", 10))
        price_entry.pack(fill="x", pady=(0, 15))
        
        Label(form_frame, text="Reorder Level:", font=("Segoe UI", 10, "bold"),
                bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
        self.reorder_level_var = StringVar()
        reorder_entry = Entry(form_frame, textvariable=self.reorder_level_var, font=("Segoe UI", 10))
        reorder_entry.pack(fill="x", pady=(0, 15))
        
        btn_frame = Frame(form_frame, bg=Config.COLORS["white"])
        btn_frame.pack(fill="x", pady=10)
        
        if self.current_user['role'] == 'admin':
            update_btn = Button(btn_frame, text="Update Item", font=("Segoe UI", 10, "bold"),
                                   bg=Config.COLORS["primary"], fg="white", padx=15, pady=8,
                                   cursor="hand2", command=self.update_item)
            update_btn.pack(fill="x", pady=5)
            
            restock_frame = Frame(form_frame, bg=Config.COLORS["white"])
            restock_frame.pack(fill="x", pady=10)
            
            Label(restock_frame, text="Restock Quantity:", font=("Segoe UI", 10),
                    bg=Config.COLORS["white"]).pack(anchor="w", pady=(0, 5))
            self.restock_qty_var = StringVar()
            restock_entry = Entry(restock_frame, textvariable=self.restock_qty_var, font=("Segoe UI", 10))
            restock_entry.pack(fill="x", pady=(0, 10))
            
            restock_btn = Button(restock_frame, text="Restock Item", font=("Segoe UI", 10, "bold"),
                                    bg=Config.COLORS["success"], fg="white", padx=15, pady=8,
                                    cursor="hand2", command=self.restock_item)
            restock_btn.pack(fill="x", pady=5)
    
    def update_item(self):
        if not hasattr(self, 'selected_item_id'):
            messagebox.showwarning("No Selection", "Please select an item first")
            return
        
        try:
            item_name = self.item_name_var.get()
            quantity = int(self.quantity_var.get())
            price = float(self.price_var.get())
            reorder_level = int(self.reorder_level_var.get())
            
            if not item_name:
                messagebox.showerror("Error", "Item name is required")
                return
            
            result = self.db.update_inventory_item(self.selected_item_id, item_name, quantity, price, reorder_level)
            
            if result:
                messagebox.showinfo("Success", "Item updated successfully")
                self.load_inventory()
                self.load_item_details(self.selected_item_id)
            else:
                messagebox.showerror("Error", "Failed to update item")
        except ValueError:
            messagebox.showerror("Error", "Invalid quantity, price, or reorder level")
    
    def restock_item(self):
        if not hasattr(self, 'selected_item_id'):
            messagebox.showwarning("No Selection", "Please select an item first")
            return
        
        try:
            qty = int(self.restock_qty_var.get())
            if qty <= 0:
                messagebox.showerror("Error", "Quantity must be greater than 0")
                return
            
            result = self.db.restock_item(self.selected_item_id, qty)
            
            if result:
                messagebox.showinfo("Success", f"Added {qty} units to inventory")
                self.load_inventory()
                self.load_item_details(self.selected_item_id)
                self.restock_qty_var.set("")
            else:
                messagebox.showerror("Error", "Failed to restock item")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity")
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()