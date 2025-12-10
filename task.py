# task.py

import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime
from db import conn, cursor

def clear_window(root):
    for widget in root.winfo_children():
        widget.destroy()

def validate_due_date(date_str):
    try:
        due = datetime.strptime(date_str, "%Y-%m-%d").date()
        return due >= datetime.now().date()
    except ValueError:
        return False

def notify_overdue_tasks():
    cursor.execute("SELECT title, due_date FROM tasks WHERE due_date < DATE('now') AND status != 'Completed'")
    overdue = cursor.fetchall()
    if overdue:
        msg = "\n".join([f"{t} (Due: {d})" for t, d in overdue])
        messagebox.showwarning("⚠️ Overdue Tasks", f"The following tasks are overdue:\n\n{msg}")

# ========================== ADD TASK ==========================
def add_task_window(root, back_callback):
    clear_window(root)
    root.configure(bg="#eef2f7")
    tk.Label(root, text="➕ Add New Task (Unassigned)", font=("Segoe UI", 18, "bold"), bg="#eef2f7").pack(pady=20)

    frame = tk.Frame(root, bg="#eef2f7")
    frame.pack()

    title_var = tk.StringVar()
    desc_var = tk.StringVar()
    prio_var = tk.StringVar()
    dept_var = tk.StringVar()

    tk.Label(frame, text="Title:", bg="#eef2f7").grid(row=0, column=0, sticky="e", padx=10, pady=5)
    tk.Entry(frame, textvariable=title_var, width=30).grid(row=0, column=1)

    tk.Label(frame, text="Description:", bg="#eef2f7").grid(row=1, column=0, sticky="e", padx=10, pady=5)
    tk.Entry(frame, textvariable=desc_var, width=30).grid(row=1, column=1)

    tk.Label(frame, text="Due Date:", bg="#eef2f7").grid(row=2, column=0, sticky="e", padx=10, pady=5)
    due_entry = DateEntry(frame, date_pattern='yyyy-mm-dd', width=27)
    due_entry.grid(row=2, column=1)

    tk.Label(frame, text="Priority (High/Normal):", bg="#eef2f7").grid(row=3, column=0, sticky="e", padx=10, pady=5)
    tk.Entry(frame, textvariable=prio_var, width=30).grid(row=3, column=1)

    tk.Label(frame, text="Department:", bg="#eef2f7").grid(row=4, column=0, sticky="e", padx=10, pady=5)
    dept_combo = ttk.Combobox(frame, textvariable=dept_var, values=["IT", "HR", "Marketing", "Finance", "Operations"],
                              state="readonly", width=28)
    dept_combo.grid(row=4, column=1)

    def save_task():
        title = title_var.get().strip()
        desc = desc_var.get().strip()
        due = due_entry.get_date().strftime("%Y-%m-%d")
        prio = prio_var.get().strip().capitalize()
        dept = dept_var.get().strip()

        if not title or not prio or not due or not dept:
            messagebox.showerror("Error", "Please fill in all fields.")
            return
        if prio not in ["High", "Normal"]:
            messagebox.showerror("Error", "Priority must be 'High' or 'Normal'.")
            return
        if not validate_due_date(due):
            messagebox.showerror("Error", "Due date cannot be in the past.")
            return

        # Add the task
        cursor.execute("INSERT INTO tasks (title, description, due_date, priority, department) VALUES (?, ?, ?, ?, ?)",
                       (title, desc, due, prio, dept))
        conn.commit()

        # Auto-assign if possible
        cursor.execute("""
            SELECT e.id, e.name, COUNT(t.id) as task_count
            FROM employees e
            LEFT JOIN tasks t ON e.id = t.assigned_to AND t.status != 'Completed'
            WHERE e.status='Available' AND e.department=?
            GROUP BY e.id
            ORDER BY task_count ASC
        """, (dept,))
        candidates = cursor.fetchall()

        eligible = [(eid, name, count) for eid, name, count in candidates if count < 7]

        if eligible:
            eid, ename, task_count = eligible[0]
            cursor.execute("UPDATE tasks SET assigned_to=? WHERE id=(SELECT MAX(id) FROM tasks)", (eid,))
            conn.commit()
            messagebox.showinfo("✅ Auto Assignment",
                                f'Task auto-assigned to {ename}.\nThey now have {task_count + 1} total tasks.')
        else:
            messagebox.showinfo("ℹ️ Task Not Assigned",
                                "Task added but not assigned.\nAll employees in this department already have 7 or more tasks.")

    tk.Button(root, text="Add Task", bg="#4CAF50", fg="white", width=20, command=save_task).pack(pady=10)
    tk.Button(root, text="Back to Menu", bg="#007acc", fg="white", width=20, command=back_callback).pack()

# ========================== ASSIGN TASK ==========================
def assign_task_window(root, back_callback):
    clear_window(root)
    root.configure(bg="#eef2f7")
    tk.Label(root, text="🎯 Assign Task to Employee", font=("Segoe UI", 18, "bold"), bg="#eef2f7").pack(pady=20)

    form = tk.Frame(root, bg="#eef2f7")
    form.pack()

    tk.Label(form, text="Select Task:", bg="#eef2f7").grid(row=0, column=0, padx=10, pady=5, sticky="e")
    task_dropdown = ttk.Combobox(form, width=40, state="readonly")

    cursor.execute("""
        SELECT id, title, priority, department 
        FROM tasks 
        WHERE assigned_to IS NULL 
        ORDER BY CASE WHEN priority='High' THEN 0 ELSE 1 END, due_date
    """)
    task_data = cursor.fetchall()
    task_dict = {}
    task_dept_map = {}
    for tid, title, prio, dept in task_data:
        key = f"{tid}: {title} [{prio}]"
        task_dict[key] = tid
        task_dept_map[tid] = dept
    task_dropdown["values"] = list(task_dict.keys())
    task_dropdown.grid(row=0, column=1)

    tk.Label(form, text="Due Date:", bg="#eef2f7").grid(row=1, column=0, padx=10, pady=5, sticky="e")
    due_label = tk.Label(form, text="N/A", bg="#eef2f7", font=("Segoe UI", 10, "bold"))
    due_label.grid(row=1, column=1, sticky="w")

    emp_dropdown = ttk.Combobox(form, width=40, state="readonly")
    emp_dict = {}
    overload_info = {}

    overload_label = tk.Label(form, text="", bg="#eef2f7", fg="red", font=("Segoe UI", 9, "bold"))
    overload_label.grid(row=3, column=1, sticky="w")

    def update_due_and_filter_employees(event):
        selected = task_dropdown.get()
        tid = task_dict.get(selected)
        if not tid:
            return

        cursor.execute("SELECT due_date, title FROM tasks WHERE id=?", (tid,))
        task_row = cursor.fetchone()
        if task_row:
            due_label.config(text=task_row[0])
            task_title = task_row[1]
        else:
            due_label.config(text="N/A")
            return

        dept = task_dept_map.get(tid)
        cursor.execute("""
            SELECT id, name 
            FROM employees 
            WHERE status='Available' AND department=?
        """, (dept,))
        data = cursor.fetchall()
        emp_dict.clear()
        overload_info.clear()
        emp_dropdown.set("")
        for eid, name in data:
            cursor.execute("SELECT COUNT(*) FROM tasks WHERE assigned_to=? AND status != 'Completed'", (eid,))
            count = cursor.fetchone()[0]
            emp_dict[name] = eid
            overload_info[name] = count

        emp_dropdown["values"] = list(emp_dict.keys())

        if not emp_dict:
            messagebox.showwarning("⚠️ No Available Employees", f"No available employees found in department: {dept}")
            return

        # ✅ Auto-assign to least loaded employee IF task count < 7
        under_limit = {name: c for name, c in overload_info.items() if c < 7}
        if under_limit:
            best_emp = min(under_limit, key=under_limit.get)
            best_eid = emp_dict[best_emp]
            new_count = overload_info[best_emp] + 1
            cursor.execute("UPDATE tasks SET assigned_to=? WHERE id=?", (best_eid, tid))
            conn.commit()
            messagebox.showinfo("✅ Auto-Assigned",
                f'Task "{task_title}" (Due: {task_row[0]}) auto-assigned to {best_emp}.\n'
                f'They now have {new_count} total tasks.')

            del task_dict[selected]
            task_dropdown["values"] = list(task_dict.keys())
            task_dropdown.set("")
            due_label.config(text="N/A")
            emp_dropdown["values"] = []
            emp_dropdown.set("")
            overload_label.config(text="")
        else:
            messagebox.showinfo("⛔ Task Not Assigned", f"All employees in '{dept}' already have 7+ tasks.\n"
                                                       f"Task will remain unassigned until someone is available.")

    task_dropdown.bind("<<ComboboxSelected>>", update_due_and_filter_employees)

    tk.Label(form, text="Select Employee:", bg="#eef2f7").grid(row=2, column=0, padx=10, pady=5, sticky="e")
    emp_dropdown.grid(row=2, column=1)

    def show_load(event):
        name = emp_dropdown.get()
        count = overload_info.get(name, 0)
        if count >= 7:
            overload_label.config(text="⚠️ Overloaded (7+ tasks)")
        elif count <= 1:
            overload_label.config(text="✅ Underworked (0–1 task)")
        else:
            overload_label.config(text="")

    emp_dropdown.bind("<<ComboboxSelected>>", show_load)

    def assign():
        task_key = task_dropdown.get()
        emp_key = emp_dropdown.get()
        if not task_key or not emp_key:
            messagebox.showerror("Error", "Please select both task and employee.")
            return
        count = overload_info.get(emp_key, 0)
        if count >= 7:
            messagebox.showwarning("Blocked", f"{emp_key} is overloaded with {count} tasks.\n"
                                              f"Please choose someone else or wait until their load reduces.")
            return
        tid = task_dict[task_key]
        eid = emp_dict[emp_key]
        cursor.execute("UPDATE tasks SET assigned_to=? WHERE id=?", (eid, tid))
        conn.commit()
        messagebox.showinfo("Success", f"Task assigned to {emp_key}")

        del task_dict[task_key]
        task_dropdown["values"] = list(task_dict.keys())
        task_dropdown.set("")
        due_label.config(text="N/A")
        emp_dropdown["values"] = []
        emp_dropdown.set("")
        overload_label.config(text="")

    tk.Button(root, text="Assign Task", bg="#4CAF50", fg="white", width=20, command=assign).pack(pady=10)
    tk.Button(root, text="Back to Menu", bg="#007acc", fg="white", width=20, command=back_callback).pack(pady=5)
# ===== MANAGE UNASSIGNED TASKS =====
def manage_tasks_window(root, back_callback):
    clear_window(root)
    root.configure(bg="#eef2f7")
    tk.Label(root, text="🗂️ Manage Unassigned Tasks", font=("Segoe UI", 18, "bold"), bg="#eef2f7").pack(pady=20)

    tree = ttk.Treeview(root, columns=("ID", "Title", "Due Date", "Priority"), show='headings', height=12)
    for col in tree["columns"]:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=180)
    tree.pack(pady=10)

    def load_data():
        tree.delete(*tree.get_children())
        cursor.execute("SELECT id, title, due_date, priority FROM tasks WHERE assigned_to IS NULL")
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)

    def delete_task():
        selected = tree.focus()
        if not selected:
            messagebox.showerror("Error", "Please select a task to delete.")
            return
        tid = tree.item(selected, "values")[0]
        confirm = messagebox.askyesno("Confirm", f"Delete task ID {tid}?")
        if confirm:
            cursor.execute("DELETE FROM tasks WHERE id=?", (tid,))
            conn.commit()
            load_data()

    def update_task():
        selected = tree.focus()
        if not selected:
            messagebox.showerror("Error", "Please select a task to update.")
            return

        tid, old_title, old_due, old_prio = tree.item(selected, "values")
        win = tk.Toplevel(root)
        win.title("Update Task")
        win.geometry("350x250")
        win.configure(bg="#f9f9f9")

        tk.Label(win, text="Title:").grid(row=0, column=0, padx=10, pady=10)
        title_entry = tk.Entry(win, width=25)
        title_entry.insert(0, old_title)
        title_entry.grid(row=0, column=1)

        tk.Label(win, text="Due Date:").grid(row=1, column=0, padx=10, pady=10)
        due_entry = DateEntry(win, date_pattern="yyyy-mm-dd", width=22)
        due_entry.set_date(old_due)
        due_entry.grid(row=1, column=1)

        tk.Label(win, text="Priority:").grid(row=2, column=0, padx=10, pady=10)
        prio_entry = tk.Entry(win, width=25)
        prio_entry.insert(0, old_prio)
        prio_entry.grid(row=2, column=1)

        def save():
            new_title = title_entry.get().strip()
            new_due = due_entry.get_date().strftime("%Y-%m-%d")
            new_prio = prio_entry.get().strip()
            if not new_title or not new_prio:
                messagebox.showerror("Error", "Fields cannot be empty.")
                return
            cursor.execute("UPDATE tasks SET title=?, due_date=?, priority=? WHERE id=?",
                           (new_title, new_due, new_prio, tid))
            conn.commit()
            win.destroy()
            load_data()

        tk.Button(win, text="Save", bg="#4CAF50", fg="white", width=20, command=save).grid(row=3, column=0, columnspan=2, pady=15)

    # Action Buttons
    button_frame = tk.Frame(root, bg="#eef2f7")
    button_frame.pack(pady=10)

    tk.Button(button_frame, text="Update Selected", bg="#5c63ff", fg="white", width=20, command=update_task).grid(row=0, column=0, padx=10)
    tk.Button(button_frame, text="Delete Selected", bg="#dc3545", fg="white", width=20, command=delete_task).grid(row=0, column=1, padx=10)
    tk.Button(button_frame, text="Back to Menu", bg="#007acc", fg="white", width=20, command=back_callback).grid(row=0, column=2, padx=10)

    load_data()

# ========================== VIEW ASSIGNED TASKS ==========================
def view_assigned_tasks_window(root, back_callback):
    clear_window(root)
    root.configure(bg="#eef2f7")
    tk.Label(root, text="📋 Assigned Tasks", font=("Segoe UI", 18, "bold"), bg="#eef2f7").pack(pady=20)

    notify_overdue_tasks()

    tree = ttk.Treeview(root, columns=("Task ID", "Title", "Due", "Employee", "Status"), show='headings', height=15)
    for col in tree["columns"]:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=180)
    tree.pack(pady=10)

    cursor.execute("""
        SELECT t.id, t.title, t.due_date, e.name, t.status
        FROM tasks t
        JOIN employees e ON t.assigned_to = e.id
    """)
    for row in cursor.fetchall():
        tree.insert("", "end", values=row)

    tk.Button(root, text="Back to Menu", bg="#007acc", fg="white", width=25, command=back_callback).pack(pady=10)

# ========================== MARK TASK COMPLETED ==========================
def mark_task_completed_window(root, back_callback):
    clear_window(root)
    root.configure(bg="#eef2f7")
    tk.Label(root, text="✅ Mark Task as Completed", font=("Segoe UI", 18, "bold"), bg="#eef2f7").pack(pady=20)

    tree = ttk.Treeview(root, columns=("ID", "Title", "Employee", "Status"), show='headings', height=15)
    for col in tree["columns"]:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=180)
    tree.pack(pady=10)

    def load_data():
        tree.delete(*tree.get_children())
        cursor.execute("""
            SELECT t.id, t.title, e.name, t.status
            FROM tasks t
            JOIN employees e ON t.assigned_to = e.id
            WHERE t.status != 'Completed'
        """)
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)

    def mark_done():
        selected = tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select a task to complete.")
            return
        tid = tree.item(selected, "values")[0]
        cursor.execute("UPDATE tasks SET status='Completed' WHERE id=?", (tid,))
        conn.commit()
        load_data()
        messagebox.showinfo("Done", "Task marked as completed.")

    tk.Button(root, text="✔️ Mark Selected as Completed", bg="#4CAF50", fg="white", width=25, command=mark_done).pack(pady=10)
    tk.Button(root, text="Back to Menu", bg="#007acc", fg="white", width=25, command=back_callback).pack(pady=10)
    load_data()
