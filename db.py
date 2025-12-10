# db.py

import sqlite3

# Connect to SQLite database (or create it)
conn = sqlite3.connect("workload_system.db")
cursor = conn.cursor()

# Updated employees table – includes department
cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    role TEXT NOT NULL,
    department TEXT NOT NULL,
    status TEXT DEFAULT 'Available'  -- Available or Busy
)
""")

# Updated tasks table – includes department
cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    due_date TEXT,
    priority TEXT,                          -- High or Normal
    department TEXT NOT NULL,               -- Matches with employee department
    status TEXT DEFAULT 'Pending',          -- Pending, In Progress, Completed
    assigned_to INTEGER,
    completion_date TEXT,
    FOREIGN KEY(assigned_to) REFERENCES employees(id)
)
""")

# Task history table for future tracking (optional)
cursor.execute("""
CREATE TABLE IF NOT EXISTS task_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER,
    employee_id INTEGER,
    action TEXT,
    timestamp TEXT,
    FOREIGN KEY(task_id) REFERENCES tasks(id),
    FOREIGN KEY(employee_id) REFERENCES employees(id)
)
""")

conn.commit()
