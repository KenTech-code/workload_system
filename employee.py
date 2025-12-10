# employee.py

import tkinter as tk
from tkinter import messagebox, ttk
from db import conn, cursor

DEPARTMENTS = ["IT", "HR", "Marketing", "Finance", "Operations"]

# ========== ADD EMPLOYEE SCREEN ==========
def add_employee_window(root, back_callback):
    clear_window(root)
    root.configure(bg="#eef2f7")
    tk.Label(root, text="➕ Add New Employee", font=("Segoe UI", 18, "bold"), bg="#eef2f7").pack(pady=20)

    frame = tk.Frame(root, bg="#eef2f7")
    frame.pack()

    tk.Label(frame, text="Full Name:", bg="#eef2f7", font=("Segoe UI", 11)).grid(row=0, column=0, sticky="e", padx=10, pady=10)
    name_entry = tk.Entry(frame, width=30, font=("Segoe UI", 10))
    name_entry.grid(row=0, column=1)

    tk.Label(frame, text="Role:", bg="#eef2f7", font=("Segoe UI", 11)).grid(row=1, column=0, sticky="e", padx=10, pady=10)
    role_entry = tk.Entry(frame, width=30, font=("Segoe UI", 10))
    role_entry.grid(row=1, column=1)

    tk.Label(frame, text="Department:", bg="#eef2f7", font=("Segoe UI", 11)).grid(row=2, column=0, sticky="e", padx=10, pady=10)
    dept_var = tk.StringVar()
    dept_combo = ttk.Combobox(frame, textvariable=dept_var, values=DEPARTMENTS, state="readonly", font=("Segoe UI", 10), width=28)
    dept_combo.grid(row=2, column=1)

    tk.Label(frame, text="Status:", bg="#eef2f7", font=("Segoe UI", 11)).grid(row=3, column=0, sticky="e", padx=10, pady=10)
    status_var = tk.StringVar(value="Available")
    status_combo = ttk.Combobox(frame, textvariable=status_var, values=["Available", "Busy"], state="readonly", font=("Segoe UI", 10), width=28)
    status_combo.grid(row=3, column=1)

    def validate_name(name):
        return not any(char.isdigit() for char in name)

    def save_employee():
        name = name_entry.get().strip()
        role = role_entry.get().strip()
        department = dept_var.get().strip()
        status = status_var.get().strip()

        if not name or not role or not department or not status:
            messagebox.showerror("Error", "Please fill in all fields.")
            return
        if not validate_name(name):
            messagebox.showerror("Error", "Name cannot contain numbers.")
            return

        cursor.execute("INSERT INTO employees (name, role, department, status) VALUES (?, ?, ?, ?)",
                       (name, role, department, status))
        conn.commit()
        messagebox.showinfo("Success", "Employee added.")

    button_frame = tk.Frame(root, bg="#eef2f7")
    button_frame.pack(pady=20)

    tk.Button(button_frame, text="Save", bg="#4CAF50", fg="white", width=20, command=save_employee).grid(row=0, column=0, padx=10)
    tk.Button(button_frame, text="Back to Menu", bg="#007acc", fg="white", width=20, command=back_callback).grid(row=0, column=1, padx=10)

# ========== MANAGE EMPLOYEES SCREEN ==========
def manage_employees_window(root, back_callback):
    clear_window(root)
    root.configure(bg="#eef2f7")
    tk.Label(root, text="👥 Manage Employees", font=("Segoe UI", 18, "bold"), bg="#eef2f7").pack(pady=20)

    frame = tk.Frame(root, bg="#eef2f7")
    frame.pack()

    tree = ttk.Treeview(frame, columns=("ID", "Name", "Role", "Department", "Status"), show='headings', height=10)
    tree.heading("ID", text="ID")
    tree.heading("Name", text="Name")
    tree.heading("Role", text="Role")
    tree.heading("Department", text="Department")
    tree.heading("Status", text="Status")
    tree.column("ID", width=60, anchor="center")
    tree.column("Name", width=180, anchor="center")
    tree.column("Role", width=150, anchor="center")
    tree.column("Department", width=130, anchor="center")
    tree.column("Status", width=100, anchor="center")
    tree.grid(row=0, column=0, columnspan=3, padx=20, pady=10)

    def load_employees():
        for i in tree.get_children():
            tree.delete(i)
        cursor.execute("SELECT id, name, role, department, status FROM employees")
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)

    def update_employee():
        selected = tree.focus()
        if not selected:
            messagebox.showerror("Error", "Please select an employee to update.")
            return

        eid, current_name, current_role, current_dept, current_status = tree.item(selected, "values")
        popup = tk.Toplevel(root)
        popup.title("Update Employee")
        popup.geometry("400x280")
        popup.configure(bg="#f9f9f9")

        tk.Label(popup, text="New Name:").grid(row=0, column=0, padx=10, pady=10)
        name_entry = tk.Entry(popup, width=25)
        name_entry.insert(0, current_name)
        name_entry.grid(row=0, column=1)

        tk.Label(popup, text="New Role:").grid(row=1, column=0, padx=10, pady=10)
        role_entry = tk.Entry(popup, width=25)
        role_entry.insert(0, current_role)
        role_entry.grid(row=1, column=1)

        tk.Label(popup, text="Department:").grid(row=2, column=0, padx=10, pady=10)
        dept_var = tk.StringVar(value=current_dept)
        dept_combo = ttk.Combobox(popup, textvariable=dept_var, values=DEPARTMENTS, state="readonly", width=23)
        dept_combo.grid(row=2, column=1)

        tk.Label(popup, text="Status:").grid(row=3, column=0, padx=10, pady=10)
        status_var = tk.StringVar(value=current_status)
        status_combo = ttk.Combobox(popup, textvariable=status_var, values=["Available", "Busy"], state="readonly", width=23)
        status_combo.grid(row=3, column=1)

        def submit_update():
            new_name = name_entry.get().strip()
            new_role = role_entry.get().strip()
            new_dept = dept_var.get().strip()
            new_status = status_var.get().strip()
            if not new_name or not new_role or not new_dept:
                messagebox.showerror("Error", "All fields required.")
                return
            cursor.execute("UPDATE employees SET name=?, role=?, department=?, status=? WHERE id=?",
                           (new_name, new_role, new_dept, new_status, eid))
            conn.commit()
            popup.destroy()
            load_employees()
            messagebox.showinfo("Success", "Employee updated.")

        tk.Button(popup, text="Save", bg="#4CAF50", fg="white", width=15, command=submit_update).grid(row=4, column=0, columnspan=2, pady=15)

    def delete_employee():
        selected = tree.focus()
        if not selected:
            messagebox.showerror("Error", "Please select an employee to delete.")
            return
        eid, name, *_ = tree.item(selected, "values")
        if messagebox.askyesno("Confirm", f"Delete employee {name}?"):
            cursor.execute("DELETE FROM employees WHERE id=?", (eid,))
            conn.commit()
            load_employees()
            messagebox.showinfo("Deleted", f"{name} has been removed.")

    tk.Button(frame, text="Update Selected", bg="#5c63ff", fg="white", width=20, command=update_employee).grid(row=1, column=0, pady=10)
    tk.Button(frame, text="Delete Selected", bg="#dc3545", fg="white", width=20, command=delete_employee).grid(row=1, column=1, pady=10)
    tk.Button(frame, text="Back to Menu", bg="#007acc", fg="white", width=20, command=back_callback).grid(row=1, column=2, pady=10)

    load_employees()

# ========== HELPER TO CLEAR MAIN WINDOW ==========
def clear_window(root):
    for widget in root.winfo_children():
        widget.destroy()
