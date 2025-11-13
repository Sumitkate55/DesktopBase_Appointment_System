import sqlite3
import hashlib
from datetime import datetime, date
import csv
from constants import DB_FILE

# -----------------------------
# Database manager
# -----------------------------
class DatabaseManager:
    def __init__(self, db_name=DB_FILE):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # Only admin will register once
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS admin (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password_hash TEXT
            )
        """)

        # Workers created by admin
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS workers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                role TEXT CHECK(role IN ('plumber','electrician')),
                mobile TEXT,
                hourly_rate REAL,
                inventory_charge REAL,
                notes TEXT
            )
        """)

        # Appointment / Job table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_name TEXT,
                client_mobile TEXT,
                address TEXT,
                date TEXT,             -- YYYY-MM-DD
                time TEXT,             -- HH:MM
                estimated_hours REAL,
                worker_id INTEGER,
                status TEXT DEFAULT 'Pending', -- Pending, Assigned, InProgress, Completed, Cancelled
                inventory_used_cost REAL DEFAULT 0,
                hourly_rate REAL DEFAULT 0,
                total_bill REAL DEFAULT 0,
                completed_on TEXT,
                notes TEXT,
                FOREIGN KEY(worker_id) REFERENCES workers(id)
            )
        """)

        # Settings for standard charges
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY CHECK(id=1),
                default_plumber_hourly REAL DEFAULT 200.0,
                default_electrician_hourly REAL DEFAULT 250.0,
                default_plumber_inventory REAL DEFAULT 50.0,
                default_electrician_inventory REAL DEFAULT 80.0
            )
        """)

        # Ensure settings row exists
        self.cursor.execute("INSERT OR IGNORE INTO settings (id) VALUES (1)")
        self.conn.commit()

    def hash_password(self, pwd):
        return hashlib.sha256(pwd.encode()).hexdigest()

    # Admin functions
    def admin_exists(self):
        self.cursor.execute("SELECT COUNT(*) FROM admin")
        return self.cursor.fetchone()[0] > 0

    def create_admin(self, username, password):
        try:
            self.cursor.execute("INSERT INTO admin (username, password_hash) VALUES (?,?)",
                                (username, self.hash_password(password)))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def authenticate_admin(self, username, password):
        self.cursor.execute("SELECT password_hash FROM admin WHERE username=?", (username,))
        r = self.cursor.fetchone()
        if r and r[0] == self.hash_password(password):
            return True
        return False

    # Worker functions
    def add_worker(self, name, role, mobile, hourly_rate=None, inventory_charge=None, notes=""):
        # if rates not provided, fill from settings
        if hourly_rate is None or inventory_charge is None:
            self.cursor.execute("SELECT default_plumber_hourly, default_electrician_hourly, default_plumber_inventory, default_electrician_inventory FROM settings WHERE id=1")
            p_hr, e_hr, p_inv, e_inv = self.cursor.fetchone()
            if role == 'plumber':
                hourly_rate = hourly_rate if hourly_rate is not None else p_hr
                inventory_charge = inventory_charge if inventory_charge is not None else p_inv
            else:
                hourly_rate = hourly_rate if hourly_rate is not None else e_hr
                inventory_charge = inventory_charge if inventory_charge is not None else e_inv
        self.cursor.execute("INSERT INTO workers (name,role,mobile,hourly_rate,inventory_charge,notes) VALUES (?,?,?,?,?,?)",
                            (name, role, mobile, hourly_rate, inventory_charge, notes))
        self.conn.commit()

    def list_workers(self):
        self.cursor.execute("SELECT id,name,role,mobile,hourly_rate,inventory_charge,notes FROM workers ORDER BY name")
        return self.cursor.fetchall()

    def get_worker(self, worker_id):
        self.cursor.execute("SELECT id,name,role,mobile,hourly_rate,inventory_charge,notes FROM workers WHERE id=?", (worker_id,))
        return self.cursor.fetchone()

    def update_worker(self, worker_id, name, role, mobile, hourly_rate, inventory_charge, notes):
        self.cursor.execute("UPDATE workers SET name=?,role=?,mobile=?,hourly_rate=?,inventory_charge=?,notes=? WHERE id=?",
                            (name,role,mobile,hourly_rate,inventory_charge,notes,worker_id))
        self.conn.commit()

    def delete_worker(self, worker_id):
        # Note: existing appointments remain but worker_id will stay (admin responsibility)
        self.cursor.execute("DELETE FROM workers WHERE id=?", (worker_id,))
        self.conn.commit()

    # Appointment functions
    def add_appointment(self, client_name, client_mobile, address, date_str, time_str, estimated_hours, worker_id, notes=""):
        # Get worker rates at time of creation
        worker = self.get_worker(worker_id)
        if not worker:
            raise ValueError("Worker not found")
        # Indices: 0 id, 1 name, 2 role, 3 mobile, 4 hourly_rate, 5 inventory_charge, 6 notes
        hourly_rate = worker[4] 
        inventory_charge = worker[5]
        self.cursor.execute("""
            INSERT INTO appointments (client_name,client_mobile,address,date,time,estimated_hours,worker_id,hourly_rate,inventory_used_cost,notes,status)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, (client_name, client_mobile, address, date_str, time_str, estimated_hours, worker_id, hourly_rate, inventory_charge, notes, 'Assigned'))
        self.conn.commit()

    def list_appointments(self, include_all=True):
        if include_all:
            self.cursor.execute("SELECT * FROM appointments ORDER BY date,time")
        else:
            self.cursor.execute("SELECT * FROM appointments WHERE status!='Completed' ORDER BY date,time")
        return self.cursor.fetchall()

    def get_appointment(self, appt_id):
        self.cursor.execute("SELECT * FROM appointments WHERE id=?", (appt_id,))
        return self.cursor.fetchone()

    def update_appointment_status(self, appt_id, status, inventory_used_cost=None, actual_hours=None):
        # When marking completed, compute total bill
        if status == 'Completed':
            appt = self.get_appointment(appt_id)
            if not appt:
                return False
            # appt columns order: (id,client_name,...,estimated_hours,worker_id,status,inventory_used_cost,hourly_rate,total_bill,completed_on,...)
            hourly_rate = appt[10] # Worker's hourly rate stored in appointment
            est_hours = appt[6]
            inv_cost = inventory_used_cost if inventory_used_cost is not None else appt[9]
            # Use actual_hours if provided, otherwise fall back to estimated_hours
            hours = actual_hours if actual_hours is not None else est_hours 
            total = round(hours * hourly_rate + inv_cost, 2)
            completed_on = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.cursor.execute("UPDATE appointments SET status=?, inventory_used_cost=?, total_bill=?, completed_on=? WHERE id=?",
                                (status, inv_cost, total, completed_on, appt_id))
        else:
            self.cursor.execute("UPDATE appointments SET status=? WHERE id=?", (status, appt_id))
        self.conn.commit()
        return True

    def delete_appointment(self, appt_id):
        self.cursor.execute("DELETE FROM appointments WHERE id=?", (appt_id,))
        self.conn.commit()

    # Settings
    def get_settings(self):
        self.cursor.execute("SELECT default_plumber_hourly, default_electrician_hourly, default_plumber_inventory, default_electrician_inventory FROM settings WHERE id=1")
        return self.cursor.fetchone()

    def update_settings(self, p_hr, e_hr, p_inv, e_inv):
        self.cursor.execute("UPDATE settings SET default_plumber_hourly=?,default_electrician_hourly=?,default_plumber_inventory=?,default_electrician_inventory=? WHERE id=1",
                            (p_hr,e_hr,p_inv,e_inv))
        self.conn.commit()

    # Reporting
    def monthly_report(self, year, month):
        start = date(year, month, 1)
        if month == 12:
            end = date(year + 1, 1, 1)
        else:
            end = date(year, month + 1, 1)
        self.cursor.execute("""
            SELECT a.id, a.client_name, a.client_mobile, a.address, a.date, a.time, a.estimated_hours, w.name as worker_name, w.role as worker_role,
                   a.status, a.inventory_used_cost, a.hourly_rate, a.total_bill, a.completed_on
            FROM appointments a
            LEFT JOIN workers w ON a.worker_id = w.id
            WHERE a.completed_on IS NOT NULL AND DATE(a.completed_on) >= ? AND DATE(a.completed_on) < ?
            ORDER BY a.completed_on
        """, (start.isoformat(), end.isoformat()))
        rows = self.cursor.fetchall()
        # summary
        total_income = sum(r[12] or 0 for r in rows)
        total_jobs = len(rows)
        by_worker = {}
        for r in rows:
            w = r[7] or 'Unknown'
            by_worker.setdefault(w, {'jobs': 0, 'income': 0.0})
            by_worker[w]['jobs'] += 1
            by_worker[w]['income'] += (r[12] or 0)
        return {'rows': rows, 'total_income': total_income, 'total_jobs': total_jobs, 'by_worker': by_worker}

    def export_report_csv(self, report, path):
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Job ID','Client','Mobile','Address','Date','Time','Estimated Hours','Worker','Worker Role','Status','Inventory Cost','Hourly Rate','Total Bill','Completed On'])
            for r in report['rows']:
                writer.writerow(r)
            # summary lines
            writer.writerow([])
            writer.writerow(['Total Jobs', report['total_jobs']])
            writer.writerow(['Total Income', report['total_income']])
            writer.writerow([])
            writer.writerow(['Worker','Jobs','Income'])
            for w, data in report['by_worker'].items():
                writer.writerow([w, data['jobs'], data['income']])