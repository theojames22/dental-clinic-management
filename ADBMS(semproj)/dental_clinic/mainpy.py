import tkinter as tk
from databasepy import *
from login_gui import *

class DentalClinicApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(Config.APP_NAME)
        self.root.geometry(f"{Config.WINDOW_WIDTH}x{Config.WINDOW_HEIGHT}")
        self.root.minsize(Config.MIN_WIDTH, Config.MIN_HEIGHT)
        
        self.db = Database()
        self.login_gui = LoginGUI(self.root, self.db)
    
    def run(self):
        self.login_gui.show()
        self.root.mainloop()

if __name__ == "__main__":
    app = DentalClinicApp()
    app.run()