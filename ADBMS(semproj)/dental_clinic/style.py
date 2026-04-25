from tkinter import *
from databasepy import Config

class Styles:
    @staticmethod
    def create_styled_entry(parent, placeholder, show=None):
        entry = Entry(
            parent,
            font=("Segoe UI", 11),
            bd=1,
            relief="solid",
            bg=Config.COLORS["white"],
            fg=Config.COLORS["text_light"],
            highlightbackground=Config.COLORS["border"],
            highlightthickness=1,
            show=show
        )
        
        entry.insert(0, placeholder)
        
        def on_focus_in(e):
            if entry.get() == placeholder:
                entry.delete(0, END)
                entry.config(fg=Config.COLORS["text"])
        
        def on_focus_out(e):
            if not entry.get():
                entry.insert(0, placeholder)
                entry.config(fg=Config.COLORS["text_light"])
        
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        
        return entry
    
    @staticmethod
    def create_styled_button(parent, text, command, bg_color=None, hover_color=None):
        if bg_color is None:
            bg_color = Config.COLORS["primary"]
        if hover_color is None:
            hover_color = Config.COLORS["primary_dark"]
            
        btn = Button(
            parent,
            text=text,
            font=("Segoe UI", 12, "bold"),
            bg=bg_color,
            fg="white",
            bd=0,
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=12,
            command=command
        )
        
        def on_enter(e):
            btn.config(bg=hover_color)
        
        def on_leave(e):
            btn.config(bg=bg_color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return btn
    
    @staticmethod
    def create_stats_card(parent, stats):
        card = Frame(parent, bg=Config.COLORS["white"], relief="solid", bd=1, width=250, height=120)
        card.pack(side="left", padx=5, fill="x", expand=True)
        card.pack_propagate(False)
        
        icon_label = Label(
            card,
            text=stats["icon"],
            font=("Segoe UI", 32),
            bg=Config.COLORS["white"],
            fg=stats["color"]
        )
        icon_label.place(x=15, y=15)
        
        value_label = Label(
            card,
            text=stats["value"],
            font=("Segoe UI", 24, "bold"),
            bg=Config.COLORS["white"],
            fg=Config.COLORS["text"]
        )
        value_label.place(x=80, y=15)
        
        change_color = Config.COLORS["success"] if stats["change"].startswith("+") else Config.COLORS["text_light"]
        change_label = Label(
            card,
            text=stats["change"],
            font=("Segoe UI", 10, "bold"),
            bg=Config.COLORS["white"],
            fg=change_color
        )
        change_label.place(x=80, y=50)
        
        title_label = Label(
            card,
            text=stats["title"],
            font=("Segoe UI", 10),
            bg=Config.COLORS["white"],
            fg=Config.COLORS["text_light"]
        )
        title_label.place(x=80, y=75)
        
        return card