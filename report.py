import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.cm as cm
from db import cursor
from datetime import datetime

def show_reports():
    win = tk.Toplevel()
    win.title("📊 Reports & Visual Insights")
    win.geometry("450x600")
    win.configure(bg="#f2f5fa")

    tk.Label(win, text="📈 Visual Reports", font=("Segoe UI", 18, "bold"), bg="#f2f5fa").pack(pady=20)

    btn_frame = tk.Frame(win, bg="#f2f5fa")
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="📊 Workload by Employee", bg="#007acc", fg="white", font=("Segoe UI", 10, "bold"),
              width=35, height=2, command=workload_by_employee).pack(pady=10)

    tk.Button(btn_frame, text="🥧 Task Status Breakdown", bg="#5c63ff", fg="white", font=("Segoe UI", 10, "bold"),
              width=35, height=2, command=task_status_pie).pack(pady=10)

    tk.Button(btn_frame, text="📉 Completed vs Pending Tasks", bg="#4CAF50", fg="white", font=("Segoe UI", 10, "bold"),
              width=35, height=2, command=completion_vs_pending).pack(pady=10)

    tk.Button(btn_frame, text="🏢 Workload by Department", bg="#6c757d", fg="white", font=("Segoe UI", 10, "bold"),
              width=35, height=2, command=workload_by_department).pack(pady=10)

    tk.Button(btn_frame, text="🔥 Task Urgency Heatmap", bg="#dc3545", fg="white", font=("Segoe UI", 10, "bold"),
              width=35, height=2, command=task_urgency_heatmap).pack(pady=10)

    tk.Button(btn_frame, text="❌ Close Window", bg="#343a40", fg="white", font=("Segoe UI", 10),
              width=35, height=2, command=win.destroy).pack(pady=20)

def workload_by_employee():
    cursor.execute("""
        SELECT e.name, COUNT(t.id)
        FROM employees e
        LEFT JOIN tasks t ON e.id = t.assigned_to AND t.status != 'Completed'
        GROUP BY e.name
    """)
    data = cursor.fetchall()
    if not data:
        messagebox.showinfo("Info", "No tasks found.")
        return

    names = [row[0] for row in data]
    counts = [row[1] for row in data]

    plt.figure(figsize=(9, 5))
    bars = plt.bar(names, counts)
    plt.title("📊 Pending Workload by Employee")
    plt.xlabel("Employee Name")
    plt.ylabel("Number of Pending Tasks")
    plt.xticks(rotation=25)
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 0.3, int(yval), ha='center', fontsize=9)
    plt.tight_layout()
    plt.show()

def task_status_pie():
    cursor.execute("SELECT status, COUNT(*) FROM tasks GROUP BY status")
    data = cursor.fetchall()
    if not data:
        messagebox.showinfo("Info", "No tasks found.")
        return

    labels = [row[0] for row in data]
    sizes = [row[1] for row in data]

    plt.figure(figsize=(6, 6))
    explode = [0.05]*len(sizes)  # Slightly pop all slices
    plt.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=140, explode=explode, shadow=True)
    plt.title("🥧 Task Status Distribution")
    plt.tight_layout()
    plt.show()

def completion_vs_pending():
    cursor.execute("""
        SELECT e.name,
               SUM(CASE WHEN t.status = 'Completed' THEN 1 ELSE 0 END) as completed,
               SUM(CASE WHEN t.status != 'Completed' THEN 1 ELSE 0 END) as pending
        FROM employees e
        LEFT JOIN tasks t ON e.id = t.assigned_to
        GROUP BY e.name
    """)
    data = cursor.fetchall()
    if not data:
        messagebox.showinfo("Info", "No data available.")
        return

    names = [row[0] for row in data]
    completed = [row[1] for row in data]
    pending = [row[2] for row in data]

    x = range(len(names))
    plt.figure(figsize=(10, 6))
    plt.barh(x, completed, color="#4CAF50", label="Completed")
    plt.barh(x, pending, left=completed, color="#f57c00", label="Pending")
    plt.yticks(x, names)
    plt.xlabel("Task Count")
    plt.title("📉 Completed vs Pending Tasks per Employee")
    plt.legend()
    plt.tight_layout()
    plt.show()

# ✅ NEW: Workload by Department
def workload_by_department():
    cursor.execute("""
        SELECT department, COUNT(*) 
        FROM tasks 
        WHERE status != 'Completed'
        GROUP BY department
    """)
    data = cursor.fetchall()
    if not data:
        messagebox.showinfo("Info", "No task data by department.")
        return

    departments = [row[0] for row in data]
    counts = [row[1] for row in data]

    plt.figure(figsize=(8, 5))
    plt.bar(departments, counts, color="#17a2b8")
    plt.title("🏢 Workload by Department")
    plt.xlabel("Department")
    plt.ylabel("Number of Active Tasks")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.show()

# Heatmap based on task urgency
def task_urgency_heatmap():
    cursor.execute("""
        SELECT title, priority, due_date
        FROM tasks 
        WHERE status != 'Completed'
    """)
    data = cursor.fetchall()
    if not data:
        messagebox.showinfo("Info", "No tasks available for heatmap.")
        return

    titles = []
    urgency_scores = []

    for title, priority, due_date in data:
        try:
            due = datetime.strptime(due_date, "%Y-%m-%d").date()
            days_left = (due - datetime.today().date()).days
            score = 100
            if priority == "High":
                score += 50
            score -= max(0, days_left * 5)  # Earlier due = higher score
            titles.append(title)
            urgency_scores.append(max(score, 0))
        except:
            continue

    if not titles:
        messagebox.showinfo("Info", "No valid task deadlines found.")
        return

    norm = mcolors.Normalize(vmin=min(urgency_scores), vmax=max(urgency_scores))
    cmap = cm.get_cmap("autumn")

    plt.figure(figsize=(10, 6))
    bars = plt.barh(titles, urgency_scores, color=cmap(norm(urgency_scores)))
    plt.xlabel("Urgency Score")
    plt.title("🌡️ Task Urgency Heatmap")
    plt.tight_layout()
    plt.show()
