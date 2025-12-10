# main.py

import tkinter as tk
from tkinter import messagebox
from db import cursor
import employee
import task
import report

# === MAIN WINDOW SETUP ===
root = tk.Tk()
root.title("Employee Workload Distribution System")
root.geometry("850x600")
root.configure(bg="#eef2f7")

status_label = tk.Label(root, text="Welcome to the system!", bg="#eef2f7", fg="#333", font=("Segoe UI", 10, "bold"))
status_label.pack(pady=5)

def update_status():
    try:
        cursor.execute("""
            SELECT e.name, COUNT(t.id) as task_count
            FROM employees e
            LEFT JOIN tasks t ON e.id = t.assigned_to AND t.status != 'Completed'
            GROUP BY e.id
        """)
        data = cursor.fetchall()
        if data:
            most = max(data, key=lambda x: x[1])
            status_label.config(text=f"📊 Most Overloaded: {most[0]} ({most[1]} tasks)")
        else:
            status_label.config(text="📊 Most Overloaded: None")
    except:
        pass

def clear_window():
    for widget in root.winfo_children():
        if widget != status_label:
            widget.destroy()

def show_menu():
    clear_window()
    task.notify_overdue_tasks()

    tk.Label(root, text="📋 Employee Workload Distribution System", font=("Segoe UI", 18, "bold"), bg="#eef2f7").pack(pady=10)

    layout = tk.Frame(root, bg="#eef2f7")
    layout.pack(pady=5, padx=10, fill="both", expand=True)

    # Columns: Employee | Task | Report
    emp_col = tk.Frame(layout, bg="#eef2f7")
    task_col = tk.Frame(layout, bg="#eef2f7")
    rep_col = tk.Frame(layout, bg="#eef2f7")
    emp_col.grid(row=0, column=0, padx=15, sticky="n")
    task_col.grid(row=0, column=1, padx=15, sticky="n")
    rep_col.grid(row=0, column=2, padx=15, sticky="n")

    # ==== EMPLOYEE BUTTONS ====
    tk.Label(emp_col, text="👤 Employees", font=("Segoe UI", 12, "bold"), bg="#eef2f7").pack(pady=(0, 8))
    tk.Button(emp_col, text="➕ Add Employee", width=24, height=2, bg="#007acc", fg="white",
              command=lambda: employee.add_employee_window(root, show_menu)).pack(pady=5)
    tk.Button(emp_col, text="👥 Manage Employees", width=24, height=2, bg="#5c63ff", fg="white",
              command=lambda: employee.manage_employees_window(root, show_menu)).pack(pady=5)

    # ==== TASK BUTTONS ====
    tk.Label(task_col, text="📝 Tasks", font=("Segoe UI", 12, "bold"), bg="#eef2f7").pack(pady=(0, 8))
    tk.Button(task_col, text="Add Task (Unassigned)", width=24, height=2, bg="#007acc", fg="white",
              command=lambda: task.add_task_window(root, show_menu)).pack(pady=5)
    tk.Button(task_col, text="Manage Unassigned Tasks", width=24, height=2, bg="#5c63ff", fg="white",
              command=lambda: task.manage_tasks_window(root, show_menu)).pack(pady=5)
    tk.Button(task_col, text="Assign Task to Employee", width=24, height=2, bg="#007acc", fg="white",
              command=lambda: task.assign_task_window(root, show_menu)).pack(pady=5)
    tk.Button(task_col, text="View Assigned Tasks", width=24, height=2, bg="#007acc", fg="white",
              command=lambda: task.view_assigned_tasks_window(root, show_menu)).pack(pady=5)
    tk.Button(task_col, text="✅ Mark as Completed", width=24, height=2, bg="#4CAF50", fg="white",
              command=lambda: task.mark_task_completed_window(root, show_menu)).pack(pady=5)

    # ==== REPORT BUTTONS ====
    tk.Label(rep_col, text="📊 Reports", font=("Segoe UI", 12, "bold"), bg="#eef2f7").pack(pady=(0, 8))
    tk.Button(rep_col, text="📈 View Reports", width=24, height=2, bg="#28a745", fg="white",
              command=report.show_reports).pack(pady=5)

    # ==== SYSTEM EXIT ====
    tk.Button(root, text="❌ Close System", width=20, height=2, bg="#dc3545", fg="white",
              font=("Segoe UI", 10, "bold"), command=root.destroy).pack(anchor="w", padx=20, pady=(20, 10))

    update_status()

show_menu()
root.mainloop()
