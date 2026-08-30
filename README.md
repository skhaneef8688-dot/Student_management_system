# Student Management System

A menu-driven, command-line **Student Management System** built with **Python** and **MySQL**. It manages students, courses, enrollments, and grades through a normalized relational database, and includes ten analytical SQL reports. Built as a college project / portfolio piece.

---

## 1. Project Overview

This application lets an administrator (e.g., a college office) manage core academic records from a terminal:

- Maintain student and course records (full CRUD)
- Enroll students in multiple courses (many-to-many relationship)
- Record and update grades for each enrollment
- Run analytics reports (top performers, department summaries, enrollment counts, etc.)

The system is deliberately built without a web framework or ORM — plain Python + `mysql-connector-python` + hand-written SQL — so every part of the data flow is visible and easy to explain.

---

## 2. Features

### Student Management
- Add, view, search (by ID or name), view details, update, and delete students
- Fields: Student ID, Full Name, Email (unique), Phone, Date of Birth, Gender, Department

### Course Management
- Add, view, update, and delete courses
- Fields: Course ID, Course Name, Course Code (unique), Credits, Department

### Enrollment Management
- Enroll a student in a course (duplicate enrollment blocked)
- View a student's enrollments
- View all students enrolled in a course
- Remove an enrollment (with confirmation)

### Grade Management
- Add / update marks (0–100) per enrollment
- Automatic letter-grade assignment (A/B/C/D/F)
- View all grades or a specific student's grades
- Per-student performance summary: average, highest, lowest marks

### Reports & Analytics (10 reports)
1. All students with their enrolled courses
2. All students with their grades
3. Each student's average marks
4. Top-performing students
5. Highest-scoring student in each course
6. Enrollment count per course
7. Students not enrolled in any course
8. Course(s) with the highest enrollment
9. Department-wise student report
10. Complete student performance report

### Cross-cutting
- Input validation (email format, phone digits, date format, numeric ranges)
- Exception handling around every database operation
- Confirmation prompts before every delete
- Parameterized queries throughout — no string-formatted SQL, so the app is not vulnerable to SQL injection

---

## 3. Technologies Used

| Layer            | Technology                     |
|-------------------|--------------------------------|
| Language          | Python 3.9+                    |
| Database          | MySQL 8.0+                     |
| DB Connector      | `mysql-connector-python`       |
| Interface         | Command-line menu (no framework) |

---

## 4. Database Schema

Five tables, connected by foreign keys:

```
departments (department_id PK, department_name UNIQUE)
     |
     |--< students (student_id PK, full_name, email UNIQUE, phone,
     |               date_of_birth, gender, department_id FK)
     |
     |--< courses (course_id PK, course_name, course_code UNIQUE,
                    credits, department_id FK)

students --< enrollments >-- courses
  enrollments (enrollment_id PK, student_id FK, course_id FK,
               enrollment_date, UNIQUE(student_id, course_id))

enrollments --< grades  (1 grade per enrollment)
  grades (grade_id PK, enrollment_id FK UNIQUE, marks, letter_grade)
```

**Relationships:**
- One department → many students, many courses (1:N)
- Students ↔ Courses is many-to-many, resolved via `enrollments` (the junction table)
- Each `enrollment` has at most one `grade` (1:1, but optional — an enrollment can exist ungraded)

The full DDL and sample data are in [`database/schema.sql`](database/schema.sql).

### 3NF Explanation

The schema satisfies Third Normal Form:

- **1NF** — Every column holds a single atomic value (e.g., no comma-separated course lists inside a student row); every table has a primary key.
- **2NF** — Every table uses a single-column surrogate primary key (`*_id`), so there are no partial dependencies on part of a composite key. `enrollments` is the one table with a natural composite candidate key (`student_id`, `course_id`), enforced instead as a `UNIQUE` constraint alongside its own surrogate `enrollment_id` PK — this keeps foreign-key references in `grades` simple while still preventing duplicate enrollments.
- **3NF** — No non-key column depends on another non-key column (no transitive dependency). For example, `department_name` is **not** stored directly on `students` or `courses`; instead each row stores a `department_id` that references the `departments` table. This means renaming a department requires one `UPDATE`, not thousands, and eliminates any risk of the same department being spelled two different ways.
- Grade-specific attributes (`marks`, `letter_grade`) live in their own `grades` table tied to `enrollment_id`, rather than being bolted onto `students` or `courses` — a mark is a fact about a *specific enrollment*, not about the student or course in isolation.

---

## 5. Project Structure

```
student-management-system/
│
├── main.py            # Entry point: top-level menu
├── database.py         # MySQL connection handling (Database class)
├── student.py           # Student CRUD + shared validation helpers
├── course.py            # Course CRUD
├── enrollment.py         # Enrollment management (many-to-many)
├── grade.py              # Grade management + letter-grade logic
├── reports.py             # 10 analytics reports (JOIN/GROUP BY/HAVING/subqueries)
├── requirements.txt
├── database/
│   └── schema.sql        # Schema (5 tables) + sample data
├── README.md
└── .gitignore
```

---

## 6. Installation Steps

### Prerequisites
- Python 3.9 or later
- MySQL Server 8.0 or later, running locally or accessible remotely

### Steps

```bash
# 1. Clone or download the project, then move into it
cd student-management-system

# 2. (Recommended) create a virtual environment
python3 -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## 7. MySQL Setup

1. Start your MySQL server.
2. Load the schema and sample data:

   ```bash
   mysql -u root -p < database/schema.sql
   ```

   This creates the `student_management_system` database with all tables and sample records — no manual table creation needed.

3. Set your connection credentials as environment variables (the app falls back to `localhost` / `root` / empty password / `student_management_system` if these are not set):

   ```bash
   export DB_HOST=localhost
   export DB_USER=root
   export DB_PASSWORD=your_mysql_password
   export DB_NAME=student_management_system
   ```

   On Windows (PowerShell):
   ```powershell
   $env:DB_HOST="localhost"
   $env:DB_USER="root"
   $env:DB_PASSWORD="your_mysql_password"
   $env:DB_NAME="student_management_system"
   ```

---

## 8. How to Run the Application

```bash
python main.py
```

You'll see the main menu:

```
===== MAIN MENU =====
1. Student Management
2. Course Management
3. Enrollment Management
4. Grade Management
5. Reports & Analytics
0. Exit
```

Navigate using the numbered options; each submenu has its own `0` option to return to the main menu.

---

## 9. Example Operations

**Add a student** (Student Management → 1):
```
Full Name: Ishaan Gupta
Email: ishaan.gupta@example.com
Phone (digits only): 9876500000
Date of Birth (YYYY-MM-DD): 2003-04-12
Gender (Male/Female/Other): Male
Select department ID: 1
[SUCCESS] Student 'Ishaan Gupta' added successfully.
```

**Enroll a student in a course** (Enrollment Management → 1):
```
Enter Student ID: 11
Enter Course ID: 2
[SUCCESS] Student enrolled successfully.
```

**Add a grade** (Grade Management → 1):
```
Enter Enrollment ID: 15
Enter marks (0-100): 87.5
[SUCCESS] Grade added: Ishaan Gupta - Database Management Systems -> 87.5 (A)
```

**Run a report** (Reports & Analytics → 4):
```
How many top students to show? (default 3): 3
  1. Sneha Reddy - Average: 94.00
  2. Priya Nair - Average: 91.00
  3. Karan Verma - Average: 89.00
```

---

## 10. SQL Analytics Implemented

All ten reports live in `reports.py`, each backed by a distinct query:

| Report | Key SQL Techniques |
|---|---|
| Students with enrolled courses | `LEFT JOIN` (students → enrollments → courses) |
| Students with grades | `JOIN` + `LEFT JOIN` for pending grades |
| Average marks per student | `AVG()`, `GROUP BY` |
| Top-performing students | `AVG()`, `GROUP BY`, `ORDER BY ... LIMIT` |
| Highest scorer per course | Correlated subquery with `MAX()` |
| Enrollment count per course | `COUNT()`, `LEFT JOIN`, `GROUP BY` |
| Students not enrolled anywhere | `LEFT JOIN` + `WHERE ... IS NULL` (anti-join) |
| Course(s) with highest enrollment | `GROUP BY` + `HAVING` against a subquery `MAX` |
| Department-wise student report | `LEFT JOIN`, `COUNT()`, `GROUP BY` |
| Complete performance report | Multi-table `JOIN`, `COUNT(DISTINCT ...)`, `AVG()` |

---

## 11. Future Improvements

- Add authentication/roles (admin vs. read-only staff)
- Export reports to CSV/PDF
- Add a simple web front-end (Flask) on top of the existing modules
- Support course prerequisites and semester/term tracking
- Add pagination for large student/course lists
- Unit tests for validation and query logic using `pytest`

---

## Resume Bullet Points

- Designed and implemented a normalized (3NF) MySQL schema with 5 relational tables and referential-integrity constraints to manage 10 students, 8 courses, and their many-to-many enrollments.
- Built a modular, menu-driven Python CLI application using `mysql-connector-python` with parameterized queries, input validation, and exception handling to prevent SQL injection and invalid data entry.
- Developed 10 analytical SQL reports leveraging JOINs, GROUP BY, HAVING, aggregate functions, and correlated subqueries to surface metrics such as top performers, per-course top scorers, and department-wise enrollment.
- Engineered full CRUD functionality across students, courses, enrollments, and grades with automatic letter-grade assignment and confirmation-gated deletions to protect data integrity.
