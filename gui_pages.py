import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from database import DatabaseManager
# We import from database, but need to import page classes from main for navigation to avoid circular imports.

# -----------------------------
# Dialogs and Pages
# -----------------------------
class CreateAdminPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text="Create Admin", font=("Arial", 20, 'bold')).pack(pady=40)
        frm = ttk.Frame(self)
        frm.pack(padx=20, pady=20)
        ttk.Label(frm, text="Username:", font=("Arial", 12)).grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.user = ttk.Entry(frm, width=30)
        self.user.grid(row=0, column=1, pady=10)
        ttk.Label(frm, text="Password:", font=("Arial", 12)).grid(row=1, column=0, sticky='e', padx=10, pady=10)
        self.pwd = ttk.Entry(frm, show='*', width=30)
        self.pwd.grid(row=1, column=1, pady=10)
        ttk.Button(self, text='Create Admin', command=self.create_admin).pack(pady=20)

    def create_admin(self):
        u = self.user.get().strip()
        p = self.pwd.get().strip()
        if not u or not p:
            return messagebox.showerror('Error','Both fields required')
        if self.app.db.create_admin(u,p):
            messagebox.showinfo('Success','Admin created. Please login.')
            # Import here to avoid circular dependency at module level
            from main import LoginPage 
            self.app.show_frame(LoginPage) 
        else:
            messagebox.showerror('Error','Username already exists')

class LoginPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text="Admin Login", font=("Arial", 20, 'bold')).pack(pady=40)
        frm = ttk.Frame(self)
        frm.pack(padx=20, pady=20)
        ttk.Label(frm, text="Username:", font=("Arial", 12)).grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.user = ttk.Entry(frm, width=30)
        self.user.grid(row=0, column=1, pady=10)
        ttk.Label(frm, text="Password:", font=("Arial", 12)).grid(row=1, column=0, sticky='e', padx=10, pady=10)
        self.pwd = ttk.Entry(frm, show='*', width=30)
        self.pwd.grid(row=1, column=1, pady=10)
        ttk.Button(self, text='Login', command=self.login).pack(pady=20)

    def login(self):
        u = self.user.get().strip()
        p = self.pwd.get().strip()
        from main import AdminHome # Import here
        if self.app.db.authenticate_admin(u,p):
            self.app.show_frame(AdminHome)
            self.app.frames[AdminHome].refresh()
        else:
            messagebox.showerror('Error','Invalid credentials')

# -----------------------------
# Admin Home (main dashboard)
# -----------------------------
class AdminHome(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        # Imports needed for buttons
        from main import AddWorkerPage, AddAppointmentPage, ReportPage, SettingsPage, LoginPage 

        top = ttk.Frame(self)
        top.pack(fill='x', pady=10)
        ttk.Label(top, text="Admin Dashboard", font=("Arial", 18, 'bold')).pack(side='left', padx=15)
        
        btns = ttk.Frame(top)
        btns.pack(side='right', padx=15)
        ttk.Button(btns, text='Add Worker', command=lambda: app.show_frame(AddWorkerPage)).pack(side='left', padx=6)
        ttk.Button(btns, text='Add Appointment', command=lambda: self.show_add_appointment()).pack(side='left', padx=6)
        ttk.Button(btns, text='Reports', command=lambda: app.show_frame(ReportPage)).pack(side='left', padx=6)
        ttk.Button(btns, text='Settings', command=lambda: app.frames[SettingsPage].load() or app.show_frame(SettingsPage)).pack(side='left', padx=6)
        ttk.Button(btns, text='Logout', command=lambda: app.show_frame(LoginPage)).pack(side='left', padx=6)

        # Tabs for Workers and Appointments
        notebook = ttk.Notebook(self)
        notebook.pack(fill='both', expand=True, padx=15, pady=15)
        self.workers_tab = ttk.Frame(notebook)
        self.appts_tab = ttk.Frame(notebook)
        notebook.add(self.workers_tab, text='Workers')
        notebook.add(self.appts_tab, text='Appointments')

        # --- Workers tree ---
        w_frame = ttk.Frame(self.workers_tab)
        w_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Use grid for workers tab for consistency
        w_frame.grid_columnconfigure(0, weight=1) 
        w_frame.grid_rowconfigure(0, weight=1)

        self.workers_tree = ttk.Treeview(w_frame, columns=('ID','Name','Role','Mobile','Hourly','Inventory','Notes'), show='headings')
        self.workers_tree.column('ID', width=40, anchor='center')
        self.workers_tree.column('Name', width=150)
        self.workers_tree.column('Role', width=100, anchor='center')
        self.workers_tree.column('Mobile', width=100, anchor='center')
        self.workers_tree.column('Hourly', width=80, anchor='center')
        self.workers_tree.column('Inventory', width=80, anchor='center')
        self.workers_tree.column('Notes', width=150)
        for c in ('ID','Name','Role','Mobile','Hourly','Inventory','Notes'):
            self.workers_tree.heading(c,text=c)
        self.workers_tree.grid(row=0, column=0, sticky='nsew', padx=(0,0)) 
        
        w_vsb = ttk.Scrollbar(w_frame, orient='vertical', command=self.workers_tree.yview)
        self.workers_tree.configure(yscroll=w_vsb.set)
        w_vsb.grid(row=0, column=1, sticky='ns') 
        
        w_btns = ttk.Frame(w_frame)
        w_btns.grid(row=0, column=2, sticky='ns', padx=(10, 0))
        ttk.Button(w_btns, text='Edit Worker', command=self.edit_worker, width=15).pack(pady=10)
        ttk.Button(w_btns, text='Delete Worker', command=self.delete_worker, width=15).pack(pady=10)
        
        
        # --- Appointments tree (FIXED SECTION) ---
        a_frame = ttk.Frame(self.appts_tab)
        a_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Use grid for the Appointments frame layout
        a_frame.grid_columnconfigure(0, weight=1) # Treeview column expands
        a_frame.grid_rowconfigure(0, weight=1)
        
        cols = ('ID','Client','Mobile','Address','Date','Time','Est Hrs','Worker','Status','Inv Cost','Hourly','Total','Completed On')
        self.appt_tree = ttk.Treeview(a_frame, columns=cols, show='headings')
        for c in cols:
            self.appt_tree.heading(c,text=c)
            # Reduced default width to ensure all columns fit, let the grid handle overall expansion
            self.appt_tree.column(c,anchor='center', width=60) 
        self.appt_tree.column('ID', width=40)
        self.appt_tree.column('Client', width=100)
        self.appt_tree.column('Address', width=120)
        self.appt_tree.column('Completed On', width=120)
        # Treeview in the first column, allows expansion
        self.appt_tree.grid(row=0, column=0, sticky='nsew') 
        
        a_vsb = ttk.Scrollbar(a_frame, orient='vertical', command=self.appt_tree.yview)
        self.appt_tree.configure(yscroll=a_vsb.set)
        # Vertical Scrollbar in the second column
        a_vsb.grid(row=0, column=1, sticky='ns')
        
        a_btns = ttk.Frame(a_frame)
        # Button Frame in the third column (no expansion weight, fixed width)
        # **This is the key fix:** placing the buttons in a specific grid column.
        a_btns.grid(row=0, column=2, sticky='ns', padx=(10, 0)) 
        
        # Increased button width slightly to prevent wrapping issues if button text changes
        ttk.Button(a_btns, text='Edit / Bill', command=self.edit_appointment, width=22).pack(pady=8)
        ttk.Button(a_btns, text='Delete Appointment', command=self.delete_appointment, width=22).pack(pady=8)
        ttk.Button(a_btns, text='Mark InProgress', command=lambda: self.change_status('InProgress'), width=22).pack(pady=8)
        ttk.Button(a_btns, text='Mark Completed', command=lambda: self.change_status('Completed'), width=22).pack(pady=8)

    def show_add_appointment(self):
        from main import AddAppointmentPage
        self.app.frames[AddAppointmentPage].refresh_workers()
        self.app.show_frame(AddAppointmentPage)

    def refresh(self):
        # load workers
        for r in self.workers_tree.get_children():
            self.workers_tree.delete(r)
        for w in self.app.db.list_workers():
            self.workers_tree.insert('', 'end', values=w)
            
        # load appointments
        for r in self.appt_tree.get_children():
            self.appt_tree.delete(r)
            
        # (id, client_name, client_mobile, address, date, time, estimated_hours, worker_id, status, inventory_used_cost, hourly_rate, total_bill, completed_on, notes)
        for a in self.app.db.list_appointments():
            worker_name = ''
            if a[7]:
                wk = self.app.db.get_worker(a[7])
                worker_name = wk[1] if wk else ''
            
            # Values: ID, Client, Mobile, Address, Date, Time, Est Hrs, Worker, Status, Inv Cost, Hourly, Total, Completed On
            display_values = (
                a[0], a[1], a[2], a[3], a[4], a[5], a[6], 
                worker_name, a[8], a[9], a[10], a[11], a[12]
            )
            self.appt_tree.insert('', 'end', values=display_values)

    # Worker actions
    def edit_worker(self):
        item = self.workers_tree.focus()
        if not item:
            return messagebox.showerror('Error','Select worker to edit')
        wid = self.workers_tree.item(item)['values'][0]
        worker = self.app.db.get_worker(wid)
        if worker:
            EditWorkerDialog(self, self.app.db, worker, callback=self.refresh)

    def delete_worker(self):
        item = self.workers_tree.focus()
        if not item:
            return messagebox.showerror('Error','Select worker to delete')
        wid = self.workers_tree.item(item)['values'][0]
        worker_name = self.workers_tree.item(item)['values'][1]
        
        if messagebox.askyesno('Confirm',f'Delete worker: {worker_name} (ID: {wid})?\n\nThis will NOT remove their ID from existing appointments.'):
            self.app.db.delete_worker(wid)
            messagebox.showinfo('Deleted','Worker removed')
            self.refresh()

    # Appointment actions
    def edit_appointment(self):
        item = self.appt_tree.focus()
        if not item:
            return messagebox.showerror('Error','Select appointment')
        aid = self.appt_tree.item(item)['values'][0]
        from main import EditAppointmentPage
        self.app.frames[EditAppointmentPage].load_appointment(aid)
        self.app.show_frame(EditAppointmentPage)

    def delete_appointment(self):
        item = self.appt_tree.focus()
        if not item:
            return messagebox.showerror('Error','Select appointment to delete')
        aid = self.appt_tree.item(item)['values'][0]
        if messagebox.askyesno('Confirm','Delete appointment?'):
            self.app.db.delete_appointment(aid)
            messagebox.showinfo('Deleted','Appointment removed')
            self.refresh()

    def change_status(self, status):
        item = self.appt_tree.focus()
        if not item:
            return messagebox.showerror('Error','Select appointment')
        aid = self.appt_tree.item(item)['values'][0]
        if status == 'Completed':
            # prompt for actual hours and inventory used
            d = CompleteDialog(self, self.app.db, aid, callback=self.refresh)
            d.grab_set()
        else:
            self.app.db.update_appointment_status(aid, status)
            messagebox.showinfo('Status','Updated')
            self.refresh()

# -----------------------------
# Worker Management Pages/Dialogs
# -----------------------------
class AddWorkerPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text='Add Worker', font=("Arial", 16, 'bold')).pack(pady=20)
        frm = ttk.Frame(self)
        frm.pack(pady=10, padx=20)
        
        fields = [
            ('Name', 'name', 0), ('Role', 'role', 1), ('Mobile', 'mobile', 2), 
            ('Hourly Rate (optional)', 'hr', 3), ('Inventory Charge (optional)', 'inv', 4), ('Notes', 'notes', 5)
        ]
        
        self.entries = {}
        for lbl, key, row in fields:
            ttk.Label(frm, text=lbl + ":", font=("Arial", 11)).grid(row=row,column=0,sticky='e', pady=5, padx=10)
            if key == 'role':
                self.role = ttk.Combobox(frm, values=['plumber','electrician'], state='readonly', width=30)
                self.role.grid(row=row,column=1,pady=5)
            else:
                e = ttk.Entry(frm, width=30)
                e.grid(row=row,column=1,pady=5)
                self.entries[key] = e
                
        btns = ttk.Frame(self)
        btns.pack(pady=20)
        ttk.Button(btns, text='Save', command=self.save, width=15).pack(side='left', padx=10)
        from main import AdminHome # Import here
        ttk.Button(btns, text='Back', command=lambda: app.show_frame(AdminHome), width=15).pack(side='left', padx=10)

    def save(self):
        name = self.entries['name'].get().strip()
        role = self.role.get().strip()
        mobile = self.entries['mobile'].get().strip()
        hr_s = self.entries['hr'].get().strip()
        inv_s = self.entries['inv'].get().strip()
        notes = self.entries['notes'].get().strip()
        
        if not (name and role and mobile):
            return messagebox.showerror('Error','Name, role and mobile are required')
            
        try:
            hr = float(hr_s) if hr_s else None
            inv = float(inv_s) if inv_s else None
        except ValueError:
            return messagebox.showerror('Error','Rates must be numbers if provided')
            
        self.app.db.add_worker(name,role,mobile,hr,inv,notes)
        messagebox.showinfo('Saved','Worker added')
        
        # Clear fields
        for entry in self.entries.values(): entry.delete(0, 'end')
        self.role.set('')
        
        from main import AdminHome # Import here
        self.app.frames[AdminHome].refresh()
        self.app.show_frame(AdminHome)

class EditWorkerDialog(tk.Toplevel):
    def __init__(self, parent, db: DatabaseManager, worker, callback=None):
        super().__init__(parent)
        self.db = db
        self.worker = worker
        self.callback = callback
        self.title('Edit Worker')
        self.geometry('400x400')
        self.transient(parent) # Keep on top
        self.grab_set() # Modal
        
        ttk.Label(self, text=f'Edit Worker (ID: {worker[0]})', font=("Arial", 14, 'bold')).pack(pady=10)
        frm = ttk.Frame(self)
        frm.pack(padx=15, pady=10)
        
        # Fields layout: (label, index in worker tuple, entry_name)
        fields = [
            ('Name', 1, 'name'), ('Role', 2, 'role'), ('Mobile', 3, 'mobile'), 
            ('Hourly Rate', 4, 'hr'), ('Inventory Charge', 5, 'inv'), ('Notes', 6, 'notes')
        ]
        
        self.entries = {}
        for row, (lbl, index, key) in enumerate(fields):
            ttk.Label(frm, text=lbl + ":", font=("Arial", 11)).grid(row=row,column=0,sticky='e', pady=5, padx=10)
            if key == 'role':
                self.role = ttk.Combobox(frm, values=['plumber','electrician'], state='readonly', width=30)
                self.role.set(worker[index])
                self.role.grid(row=row,column=1,pady=5)
            else:
                e = ttk.Entry(frm, width=30)
                e.insert(0, str(worker[index]) if worker[index] is not None else '')
                e.grid(row=row,column=1,pady=5)
                self.entries[key] = e
                
        btns = ttk.Frame(self)
        btns.pack(pady=15)
        ttk.Button(btns, text='Save Changes', command=self.save, width=15).pack(side='left', padx=10)
        ttk.Button(btns, text='Close', command=self.destroy, width=15).pack(side='left', padx=10)

    def save(self):
        try:
            name = self.entries['name'].get().strip()
            role = self.role.get().strip()
            mobile = self.entries['mobile'].get().strip()
            hr = float(self.entries['hr'].get().strip())
            inv = float(self.entries['inv'].get().strip())
            notes = self.entries['notes'].get().strip()
        except ValueError:
            return messagebox.showerror('Error','Hourly Rate and Inventory Charge must be valid numbers.')
            
        self.db.update_worker(self.worker[0], name, role, mobile, hr, inv, notes)
        messagebox.showinfo('Saved','Worker updated')
        if self.callback:
            self.callback()
        self.destroy()

# -----------------------------
# Appointment Management Pages/Dialogs
# -----------------------------
class AddAppointmentPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text='Add Appointment', font=("Arial", 16, 'bold')).pack(pady=20)
        
        frm = ttk.Frame(self)
        frm.pack(pady=10, padx=20)
        
        labels = ['Client Name','Client Mobile','Address','Date (YYYY-MM-DD)','Time (HH:MM)','Estimated Hours']
        self.entries = {}
        
        for i,lbl in enumerate(labels):
            ttk.Label(frm, text=lbl + ":", font=("Arial", 11)).grid(row=i,column=0,sticky='e', pady=5, padx=10)
            e = ttk.Entry(frm, width=30)
            e.grid(row=i,column=1,pady=5)
            self.entries[lbl] = e
            
        # Worker Combobox
        ttk.Label(frm, text='Worker:', font=("Arial", 11)).grid(row=len(labels),column=0,sticky='e', pady=5, padx=10)
        self.worker_cb = ttk.Combobox(frm, values=[], state='readonly', width=30)
        self.worker_cb.grid(row=len(labels),column=1,pady=5)
        
        # Notes
        ttk.Label(frm, text='Notes:', font=("Arial", 11)).grid(row=len(labels)+1,column=0,sticky='e', pady=5, padx=10)
        self.notes = ttk.Entry(frm, width=30)
        self.notes.grid(row=len(labels)+1,column=1,pady=5)
        
        btns = ttk.Frame(self)
        btns.pack(pady=20)
        ttk.Button(btns, text='Save', command=self.save, width=15).pack(side='left', padx=10)
        from main import AdminHome # Import here
        ttk.Button(btns, text='Back', command=lambda: app.show_frame(AdminHome), width=15).pack(side='left', padx=10)

    def refresh_workers(self):
        """Loads the current list of workers into the combobox."""
        workers = self.app.db.list_workers()
        # Format: "ID - Name (Role)"
        worker_options = [f"{w[0]} - {w[1]} ({w[2]})" for w in workers]
        self.worker_cb['values'] = worker_options
        if worker_options:
            self.worker_cb.set(worker_options[0]) # Select first by default
        else:
            self.worker_cb.set('') # Clear if no workers

    def save(self):
        try:
            name = self.entries['Client Name'].get().strip()
            mobile = self.entries['Client Mobile'].get().strip()
            address = self.entries['Address'].get().strip()
            date_s = self.entries['Date (YYYY-MM-DD)'].get().strip()
            time_s = self.entries['Time (HH:MM)'].get().strip()
            est = float(self.entries['Estimated Hours'].get().strip())
            worker_sel = self.worker_cb.get()
            notes = self.notes.get().strip()
            
            if not worker_sel:
                return messagebox.showerror('Error','Select worker. Ensure workers are added first.')
                
            worker_id = int(worker_sel.split(' - ')[0])
            
            # Simple date validation
            datetime.strptime(date_s, '%Y-%m-%d')
            datetime.strptime(time_s, '%H:%M')
            
        except Exception as e:
            return messagebox.showerror('Error','Check inputs. Ensure Date is YYYY-MM-DD, Time is HH:MM, and Estimated Hours is a number. Details: ' + str(e))
            
        self.app.db.add_appointment(name,mobile,address,date_s,time_s,est,worker_id, notes)
        messagebox.showinfo('Saved','Appointment added and assigned')
        
        # Clear fields
        for entry in self.entries.values(): entry.delete(0, 'end')
        self.notes.delete(0, 'end')
        self.refresh_workers()
        
        from main import AdminHome # Import here
        self.app.frames[AdminHome].refresh()
        self.app.show_frame(AdminHome)

class EditAppointmentPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text='Edit Appointment / Generate Bill', font=("Arial", 16, 'bold')).pack(pady=20)
        self.appt_id = None
        
        frm = ttk.Frame(self)
        frm.pack(pady=10, padx=20)
        
        labels = ['Client Name','Client Mobile','Address','Date','Time','Estimated Hours','Worker','Status','Inventory Used (actual)','Actual Hours']
        self.fields = {}
        for i,lbl in enumerate(labels):
            ttk.Label(frm, text=lbl + ":", font=("Arial", 11)).grid(row=i,column=0,sticky='e', pady=5, padx=10)
            e = ttk.Entry(frm, width=40)
            e.grid(row=i,column=1,pady=5)
            self.fields[lbl] = e
            
        # Make Worker and Status read-only as they are for display/bill computation context
        self.fields['Worker']['state'] = 'readonly'
        self.fields['Status']['state'] = 'readonly'
        
        btns = ttk.Frame(self)
        btns.pack(pady=20)
        ttk.Button(btns, text='Save Changes (Client/Schedule)', command=self.save_changes, width=30).pack(side='left', padx=10)
        ttk.Button(btns, text='Generate Bill & Mark Completed', command=self.generate_bill, width=30).pack(side='left', padx=10)
        from main import AdminHome # Import here
        ttk.Button(btns, text='Back to Dashboard', command=lambda: app.show_frame(AdminHome), width=30).pack(side='left', padx=10)

    def load_appointment(self, appt_id):
        appt = self.app.db.get_appointment(appt_id)
        if not appt:
            return messagebox.showerror('Error','Appointment not found')
        self.appt_id = appt_id
        
        # appt tuple indices: 0 id, 1 client_name, 2 client_mobile, 3 address, 4 date, 5 time, 6 estimated_hours, 7 worker_id, 8 status, 9 inventory_used_cost, 10 hourly_rate, 11 total_bill, 12 completed_on, 13 notes
        
        # Clear and insert data
        data_map = {
            'Client Name': appt[1], 'Client Mobile': appt[2], 'Address': appt[3], 
            'Date': appt[4], 'Time': appt[5], 'Estimated Hours': str(appt[6]), 
            'Status': appt[8], 'Inventory Used (actual)': str(appt[9] if appt[9] is not None else '')
        }
        
        for lbl, val in data_map.items():
            self.fields[lbl]['state'] = 'normal' # Temporarily allow write
            self.fields[lbl].delete(0, 'end')
            self.fields[lbl].insert(0, val)
        
        # Handle read-only fields
        self.fields['Worker']['state'] = 'normal'
        self.fields['Worker'].delete(0, 'end')
        worker_name = self.app.db.get_worker(appt[7])[1] if appt[7] else 'N/A'
        self.fields['Worker'].insert(0, worker_name)
        self.fields['Worker']['state'] = 'readonly'
        self.fields['Status']['state'] = 'readonly'
        
        # Clear actual hours field for new bill generation
        self.fields['Actual Hours'].delete(0, 'end')
        

    def save_changes(self):
        if not self.appt_id:
            return messagebox.showerror('Error', 'No appointment loaded.')
            
        # Get client info and schedule details
        try:
            name = self.fields['Client Name'].get().strip()
            mobile = self.fields['Client Mobile'].get().strip()
            address = self.fields['Address'].get().strip()
            date_s = self.fields['Date'].get().strip()
            time_s = self.fields['Time'].get().strip()
            est_hours = float(self.fields['Estimated Hours'].get().strip())
            
            # Re-validate date format
            datetime.strptime(date_s, '%Y-%m-%d')
            datetime.strptime(time_s, '%H:%M')
            
        except Exception as e:
            return messagebox.showerror('Error', 'Invalid input for client/schedule fields: ' + str(e))
            
        try:
            self.app.db.cursor.execute("UPDATE appointments SET client_name=?,client_mobile=?,address=?,date=?,time=?,estimated_hours=? WHERE id=?",
                                       (name, mobile, address, date_s, time_s, est_hours, self.appt_id))
            self.app.db.conn.commit()
            messagebox.showinfo('Saved','Client and schedule details updated.')
            from main import AdminHome
            self.app.frames[AdminHome].refresh()
            self.app.show_frame(AdminHome)
        except Exception as e:
            messagebox.showerror('Database Error', str(e))


    def generate_bill(self):
        if self.fields['Status'].get() == 'Completed':
            return messagebox.showerror('Error', 'Appointment is already marked Completed. Edit to update client/schedule, not to re-generate bill.')

        try:
            inv_s = self.fields['Inventory Used (actual)'].get().strip()
            actual_hours_s = self.fields['Actual Hours'].get().strip()
            
            # Allow empty/None for these values, they will fall back to defaults/estimated
            inv = float(inv_s) if inv_s else None
            actual_hours = float(actual_hours_s) if actual_hours_s else None
            
        except ValueError:
            return messagebox.showerror('Error','Numeric values required for inventory cost and actual hours.')
            
        ok = self.app.db.update_appointment_status(self.appt_id, 'Completed', inventory_used_cost=inv, actual_hours=actual_hours)
        
        if ok:
            # show bill
            appt = self.app.db.get_appointment(self.appt_id)
            BillDialog(self, appt)
            from main import AdminHome
            self.app.frames[AdminHome].refresh()
            self.app.show_frame(AdminHome)
        else:
            messagebox.showerror('Error', 'Could not mark as Completed.')

class CompleteDialog(tk.Toplevel):
    """
    Dialog used from AdminHome to quickly mark an appointment as 'Completed'
    and input final bill details (actual hours and inventory cost).
    """
    def __init__(self, parent, db: DatabaseManager, appt_id, callback=None):
        super().__init__(parent)
        self.db = db
        self.appt_id = appt_id
        self.callback = callback
        self.title('Complete Job')
        self.geometry('350x200')
        self.transient(parent)
        
        ttk.Label(self, text='Complete Job & Compute Bill', font=("Arial", 12, 'bold')).pack(pady=10)
        frm = ttk.Frame(self)
        frm.pack(padx=10, pady=5)
        
        ttk.Label(frm, text='Inventory Used (cost):').grid(row=0,column=0,sticky='e', padx=5, pady=5)
        self.inv = ttk.Entry(frm, width=20)
        self.inv.grid(row=0,column=1,pady=5)
        
        ttk.Label(frm, text='Actual Hours:').grid(row=1,column=0,sticky='e', padx=5, pady=5)
        self.hours = ttk.Entry(frm, width=20)
        self.hours.grid(row=1,column=1,pady=5)
        
        btns = ttk.Frame(self)
        btns.pack(pady=10)
        ttk.Button(btns, text='Mark Completed', command=self.complete, width=15).pack(side='left', padx=10)
        ttk.Button(btns, text='Cancel', command=self.destroy, width=15).pack(side='left', padx=10)
        self.grab_set()

    def complete(self):
        try:
            inv_s = self.inv.get().strip()
            hrs_s = self.hours.get().strip()
            
            # Allow empty/None for flexibility
            inv = float(inv_s) if inv_s else None
            hrs = float(hrs_s) if hrs_s else None
            
        except ValueError:
            return messagebox.showerror('Error','Inventory Cost and Actual Hours must be numbers.')
            
        ok = self.db.update_appointment_status(self.appt_id, 'Completed', inventory_used_cost=inv, actual_hours=hrs)
        
        if ok:
            messagebox.showinfo('Done','Marked Completed and bill computed')
            if self.callback:
                self.callback()
            self.destroy()
        else:
            messagebox.showerror('Error', 'Could not complete the job.')

class BillDialog(tk.Toplevel):
    def __init__(self, parent, appt_row):
        super().__init__(parent)
        self.title('Invoice')
        self.geometry('600x400')
        self.transient(parent)

        ttk.Label(self, text='Final Invoice', font=("Arial", 16, 'bold')).pack(pady=10)
        
        txt = tk.Text(self, width=60, height=15, font=("Courier", 11), relief=tk.FLAT)
        txt.pack(padx=20, pady=10, fill='both', expand=True)
        
        # appt_row indices: 0 id, 1 client_name, 2 client_mobile, 3 address, 4 date, 5 time, 6 estimated_hours, 7 worker_id, 8 status, 9 inventory_used_cost, 10 hourly_rate, 11 total_bill, 12 completed_on, 13 notes
        worker_name = ''
        if appt_row[7]:
            # Access the database manager via the parent's app instance (assuming parent is a frame/page)
            wk = parent.app.db.get_worker(appt_row[7])
            worker_name = wk[1] if wk else 'Unknown'
            
        lines = []
        lines.append("-------------------------------------------------------------------")
        lines.append(f"  I N V O I C E  -  Job ID: {appt_row[0]}".center(65))
        lines.append("-------------------------------------------------------------------")
        lines.append(f"Client Name: {appt_row[1]}")
        lines.append(f"Client Mobile: {appt_row[2]}")
        lines.append(f"Service Address: {appt_row[3]}")
        lines.append(f"Assigned Worker: {worker_name}")
        lines.append(f"Date/Time: {appt_row[4]} {appt_row[5]}")
        lines.append(f"Completed On: {appt_row[12]}")
        lines.append("-------------------------------------------------------------------")
        lines.append(f"Charge Details:")
        lines.append(f"  - Hourly Rate: {appt_row[10]:.2f}")
        # Re-calculate the hours used from the total bill: (Total Bill - Inventory Cost) / Hourly Rate
        if appt_row[10] and appt_row[10] > 0 and appt_row[11] is not None and appt_row[9] is not None:
            actual_hours_used = (appt_row[11] - appt_row[9]) / appt_row[10] 
            lines.append(f"  - Actual Hours: {actual_hours_used:.2f} hours")
        else:
            lines.append(f"  - Actual Hours: N/A (Rate is 0 or calculation error)")
        lines.append(f"  - Inventory/Parts Cost: {appt_row[9]:.2f}")
        lines.append("-------------------------------------------------------------------")
        lines.append(f"T O T A L  B I L L: {appt_row[11]:.2f}".center(65))
        lines.append("-------------------------------------------------------------------")
        
        content = '\n'.join(lines)
        txt.insert('1.0', content)
        txt['state'] = 'disabled' # Make it read-only
        
        btns = ttk.Frame(self)
        btns.pack(pady=10)
        ttk.Button(btns, text='Save Invoice (.txt)', command=lambda: self.save_invoice(content), width=20).pack(side='left', padx=10)
        ttk.Button(btns, text='Close', command=self.destroy, width=20).pack(side='left', padx=10)
        self.grab_set()

    def save_invoice(self, content):
        path = filedialog.asksaveasfilename(defaultextension='.txt', filetypes=[('Text Files','*.txt'), ('All Files','*.*')], title='Save Invoice As')
        if path:
            try:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo('Saved','Invoice saved successfully!')
            except Exception as e:
                messagebox.showerror('Save Error', f"Could not save file: {e}")

# -----------------------------
# Reports and Settings
# -----------------------------
class ReportPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text='Monthly Completion Report', font=("Arial", 16, 'bold')).pack(pady=20)
        
        input_frm = ttk.Frame(self)
        input_frm.pack(pady=10)
        ttk.Label(input_frm, text='Year (YYYY):', font=("Arial", 11)).grid(row=0,column=0,sticky='e', padx=10)
        self.year = ttk.Entry(input_frm, width=10)
        self.year.grid(row=0,column=1,padx=10)
        ttk.Label(input_frm, text='Month (1-12):', font=("Arial", 11)).grid(row=0,column=2,sticky='e', padx=10)
        self.month = ttk.Entry(input_frm, width=10)
        self.month.grid(row=0,column=3,padx=10)
        
        btns = ttk.Frame(self)
        btns.pack(pady=10)
        ttk.Button(btns, text='Generate Report', command=self.generate, width=20).pack(side='left', padx=10)
        ttk.Button(btns, text='Export CSV', command=self.export_csv, width=20).pack(side='left', padx=10)
        from main import AdminHome
        ttk.Button(btns, text='Back', command=lambda: app.show_frame(AdminHome), width=20).pack(side='left', padx=10)
        
        self.out = tk.Text(self, width=100, height=20, font=("Courier", 10), relief=tk.GROOVE)
        self.out.pack(padx=20, pady=10, fill='both', expand=True)
        self.last_report = None

    def generate(self):
        try:
            y = int(self.year.get().strip())
            m = int(self.month.get().strip())
            if not (1 <= m <= 12):
                raise ValueError('Month must be 1-12')
        except Exception as e:
            return messagebox.showerror('Error', 'Invalid Year/Month input: ' + str(e))
            
        report = self.app.db.monthly_report(y,m)
        self.last_report = report
        
        self.out.delete('1.0','end')
        
        # Summary
        self.out.insert('end', f"--- Monthly Report for {y}-{m:02d} ---\n\n")
        self.out.insert('end', f"Total Jobs Completed: {report['total_jobs']}\n")
        self.out.insert('end', f"Total Income Generated: {report['total_income']:.2f}\n\n")
        
        # By Worker Summary
        self.out.insert('end', '--- Breakdown by Worker ---\n')
        self.out.insert('end', f"{'Worker Name':<20}{'Jobs':<10}{'Income':<15}\n")
        self.out.insert('end', '-'*45 + '\n')
        for w,data in report['by_worker'].items():
            self.out.insert('end', f"{w:<20}{data['jobs']:<10}{data['income']:.2f}\n")
            
        self.out.insert('end', '\n\n--- Detailed Jobs ---\n')
        # Display simplified list of jobs
        self.out.insert('end', f"{'ID':<5}{'Client':<20}{'Address':<30}{'Bill':<10}\n")
        self.out.insert('end', '-'*65 + '\n')
        for r in report['rows']:
            # r indices: 0 id, 1 client_name, 3 address, 12 total_bill
            self.out.insert('end', f"{r[0]:<5}{r[1]:<20}{r[3]:<30}{r[12]:<10.2f}\n")


    def export_csv(self):
        if not self.last_report:
            return messagebox.showerror('Error','No report generated. Please generate a report first.')
        
        path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV Files','*.csv'), ('All Files','*.*')], title='Export Report As')
        if path:
            try:
                self.app.db.export_report_csv(self.last_report, path)
                messagebox.showinfo('Saved','Report successfully exported to CSV.')
            except Exception as e:
                messagebox.showerror('Save Error', f"Could not save file: {e}")

class SettingsPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text='Settings - Default Charges', font=("Arial", 16, 'bold')).pack(pady=20)
        
        frm = ttk.Frame(self)
        frm.pack(pady=10, padx=20)
        
        fields = [
            ('Plumber Hourly Default:', 'p_hr', 0), ('Electrician Hourly Default:', 'e_hr', 1),
            ('Plumber Inventory Default:', 'p_inv', 2), ('Electrician Inventory Default:', 'e_inv', 3)
        ]
        
        self.entries = {}
        for lbl, key, row in fields:
            ttk.Label(frm, text=lbl, font=("Arial", 11)).grid(row=row,column=0,sticky='e', pady=5, padx=10)
            e = ttk.Entry(frm, width=20)
            e.grid(row=row,column=1,pady=5)
            self.entries[key] = e
            
        btns = ttk.Frame(self)
        btns.pack(pady=20)
        ttk.Button(btns, text='Load Current', command=self.load, width=15).pack(side='left', padx=10)
        ttk.Button(btns, text='Save Changes', command=self.save, width=15).pack(side='left', padx=10)
        from main import AdminHome
        ttk.Button(btns, text='Back', command=lambda: app.show_frame(AdminHome), width=15).pack(side='left', padx=10)
        
        # Load initial values when the page is created
        self.load() 

    def load(self):
        """Loads current settings from DB into the entry fields."""
        vals = self.app.db.get_settings()
        # vals: (default_plumber_hourly, default_electrician_hourly, default_plumber_inventory, default_electrician_inventory)
        
        keys = ['p_hr', 'e_hr', 'p_inv', 'e_inv']
        for i, key in enumerate(keys):
            self.entries[key].delete(0,'end')
            self.entries[key].insert(0, str(vals[i]))

    def save(self):
        try:
            p_hr = float(self.entries['p_hr'].get().strip())
            e_hr = float(self.entries['e_hr'].get().strip())
            p_inv = float(self.entries['p_inv'].get().strip())
            e_inv = float(self.entries['e_inv'].get().strip())
        except Exception as e:
            return messagebox.showerror('Error','All fields must contain valid numeric values.')
            
        self.app.db.update_settings(p_hr,e_hr,p_inv,e_inv)
        messagebox.showinfo('Saved','Default charges updated successfully.')