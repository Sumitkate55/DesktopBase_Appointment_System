import tkinter as tk
from tkinter import ttk
from database import DatabaseManager
from gui_pages import (
    LoginPage, CreateAdminPage, AdminHome, 
    AddWorkerPage, AddAppointmentPage, EditAppointmentPage, ReportPage, SettingsPage
)

# -----------------------------
# GUI Application
# -----------------------------
class ServiceApp(tk.Tk):
    def __init__(self, db: DatabaseManager):
        super().__init__()
        self.db = db
        self.title("🔧 Smart Service Appointment System - Admin Only")
        # Increased base size for better visibility and responsiveness
        self.geometry('1200x800') 
        self.configure(bg="#F4F6F7")

        style = ttk.Style(self)
        style.configure("TButton", font=("Arial", 11), padding=8) # Increased padding
        style.configure("TLabel", font=("Arial", 11))
        
        # Configure Treeview to show all data better (small style adjustments)
        style.configure("Treeview.Heading", font=('Arial', 10, 'bold'))
        style.configure("Treeview", rowheight=25, font=('Arial', 10))

        container = ttk.Frame(self)
        container.pack(fill='both', expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        # List of all pages in the application
        for F in (LoginPage, CreateAdminPage, AdminHome, AddWorkerPage, AddAppointmentPage, EditAppointmentPage, ReportPage, SettingsPage):
            frame = F(container, self)
            self.frames[F] = frame
            # All frames sit on top of each other
            frame.grid(row=0, column=0, sticky='nsew') 

        # Decide initial page: if admin exists -> login, else create admin
        if self.db.admin_exists():
            self.show_frame(LoginPage)
        else:
            self.show_frame(CreateAdminPage)

    def show_frame(self, page):
        """Raises a frame to the front."""
        frame = self.frames[page]
        frame.tkraise()

# -----------------------------
# Run the app
# -----------------------------
if __name__ == '__main__':
    # Initialize Database Manager
    db = DatabaseManager()
    
    # Initialize and run the application
    app = ServiceApp(db)
    app.mainloop()