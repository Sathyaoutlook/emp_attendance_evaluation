import sqlite3
import os
from datetime import datetime, date

DB_FILE = "data/attendance.db"

def init_db():
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                emp_id TEXT NOT NULL,
                date TEXT NOT NULL,
                check_in TEXT,
                check_out TEXT,
                FOREIGN KEY(emp_id) REFERENCES employees(id)
            )
        """)
        conn.commit()

def add_employee():
    emp_id = input("Employee ID: ").strip()
    name = input("Name: ").strip()
    dept = input("Department: ").strip()
    if not emp_id or not name or not dept:
        print("❌ All fields are required.")
        return
    with sqlite3.connect(DB_FILE) as conn:
        try:
            conn.execute("INSERT INTO employees (id, name, department) VALUES (?, ?, ?)",
                         (emp_id, name, dept))
            conn.commit()
            print("✅ Employee added.")
        except sqlite3.IntegrityError:
            print("❌ Employee ID already exists.")

def check_in(emp_id):
    today = date.today().isoformat()
    time_now = datetime.now().strftime("%H:%M:%S")
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.execute("SELECT * FROM employees WHERE id = ?", (emp_id,))
        if not cursor.fetchone():
            print("❌ Employee not found.")
            return
        cursor = conn.execute("SELECT * FROM attendance WHERE emp_id = ? AND date = ?", (emp_id, today))
        if cursor.fetchone():
            print("⚠️ Already checked in today.")
            return
        conn.execute("INSERT INTO attendance (emp_id, date, check_in) VALUES (?, ?, ?)",
                     (emp_id, today, time_now))
        conn.commit()
        print(f"✅ Checked in at {time_now}")

def check_out(emp_id):
    today = date.today().isoformat()
    time_now = datetime.now().strftime("%H:%M:%S")
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.execute("SELECT check_in FROM attendance WHERE emp_id = ? AND date = ?", (emp_id, today))
        row = cursor.fetchone()
        if not row:
            print("❌ You haven't checked in yet today.")
            return
        if row[0] is None:
            print("❌ Invalid check-in record.")
            return
        conn.execute("UPDATE attendance SET check_out = ? WHERE emp_id = ? AND date = ?",
                     (time_now, emp_id, today))
        conn.commit()
        print(f"✅ Checked out at {time_now}")

def report_menu():
    print("\nReport Type:")
    print("1. Daily")
    print("2. Monthly")
    choice = input("Choose: ").strip()
    if choice == "1":
        day = input("Enter date (YYYY-MM-DD): ").strip()
        daily_report(day)
    elif choice == "2":
        month = input("Enter month (YYYY-MM): ").strip()
        monthly_report(month)
    else:
        print("❌ Invalid choice.")

def daily_report(day):
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.execute("""
            SELECT a.emp_id, e.name, a.check_in, a.check_out
            FROM attendance a
            JOIN employees e ON a.emp_id = e.id
            WHERE a.date = ?
        """, (day,))
        rows = cursor.fetchall()
        if not rows:
            print("No records for this date.")
            return
        print(f"\n🗓️  Daily Report - {day}")
        for r in rows:
            print(f"{r[0]} | {r[1]} | IN: {r[2] or '--'} | OUT: {r[3] or '--'}")

def monthly_report(month):
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.execute("""
            SELECT e.id, e.name, COUNT(a.date)
            FROM attendance a
            JOIN employees e ON a.emp_id = e.id
            WHERE a.date LIKE ?
            GROUP BY a.emp_id
        """, (f"{month}%",))
        rows = cursor.fetchall()
        if not rows:
            print("No records for this month.")
            return
        print(f"\n📅 Monthly Summary - {month}")
        for r in rows:
            print(f"{r[0]} | {r[1]} | Days Present: {r[2]}")

def menu():
    init_db()
    while True:
        print("\n🕒 Employee Attendance Tracker")
        print("1. Add Employee")
        print("2. Check-In")
        print("3. Check-Out")
        print("4. Generate Report")
        print("0. Exit")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_employee()
        elif choice == "2":
            emp_id = input("Enter your Employee ID: ").strip()
            check_in(emp_id)
        elif choice == "3":
            emp_id = input("Enter your Employee ID: ").strip()
            check_out(emp_id)
        elif choice == "4":
            report_menu()
        elif choice == "0":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid option.")

if __name__ == "__main__":
    menu()
