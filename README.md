# Workload System

A Python application for managing employee tasks, workload distribution, and generating reports.

---

## Project Overview

Workload System helps organizations manage employee tasks efficiently. It allows adding and tracking tasks, managing employees, and generating workload reports to ensure balanced distribution of tasks.

---

## Project Structure

```
workload_system/
├── db.py          # Database connection and operations
├── employee.py    # Employee management
├── main.py        # Main entry point
├── report.py      # Generate reports
├── task.py        # Task management
└── workload_system.db  # Local database
```

---

## Requirements

- Python 3.9 or higher
- pip packages:
  - `sqlite3` (built-in)

Install any additional dependencies if needed using:
```bash
pip install -r requirements.txt
```

---

## Running the Application

1. **Clone the repository:**
```bash
git clone https://github.com/KenTech-code/workload_system.git
cd workload_system
```

2. **Run the application:**
```bash
python main.py
```

3. **Using the App:**
   - Add employees and tasks.
   - Assign tasks to employees.
   - Generate workload reports to see task distribution.

---

## Features

- Employee management
- Task creation and assignment
- Workload reports for balanced task distribution

---

## License

This project is open-source and free to use.
