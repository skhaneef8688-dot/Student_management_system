"""
student.py
----------
Student Management module: add, view, search, update, and delete students.
All queries are parameterized to prevent SQL injection.
"""

import re
from datetime import datetime
from database import db


# ----------------------------------------------------------------
# Validation helpers
# ----------------------------------------------------------------

def is_valid_email(email):
    pattern = r"^[\w\.\-]+@[\w\-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email) is not None


def is_valid_phone(phone):
    return phone.isdigit() and 7 <= len(phone) <= 15


def is_valid_date(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def prompt_non_empty(label):
    while True:
        value = input(f"{label}: ").strip()
        if value:
            return value
        print(f"  [!] {label} cannot be empty. Try again.")


# ----------------------------------------------------------------
# Department helper (shared lookup used by students & courses)
# ----------------------------------------------------------------

def list_departments():
    return db.fetchall("SELECT department_id, department_name FROM departments ORDER BY department_id")


def choose_department():
    """Displays departments and returns a valid department_id chosen by the user."""
    departments = list_departments()
    if not departments:
        print("  [!] No departments found. Please add a department to the database first.")
        return None
    print("\nAvailable Departments:")
    for d in departments:
        print(f"  {d['department_id']}. {d['department_name']}")
    valid_ids = {d["department_id"] for d in departments}
    while True:
        raw = input("Select department ID: ").strip()
        if raw.isdigit() and int(raw) in valid_ids:
            return int(raw)
        print("  [!] Invalid department ID. Please choose from the list above.")


# ----------------------------------------------------------------
# CRUD operations
# ----------------------------------------------------------------

def add_student():
    print("\n--- Add New Student ---")
    full_name = prompt_non_empty("Full Name")

    while True:
        email = prompt_non_empty("Email")
        if not is_valid_email(email):
            print("  [!] Invalid email format.")
            continue
        existing = db.fetchone("SELECT student_id FROM students WHERE email = %s", (email,))
        if existing:
            print("  [!] A student with this email already exists.")
            continue
        break

    while True:
        phone = prompt_non_empty("Phone (digits only)")
        if is_valid_phone(phone):
            break
        print("  [!] Invalid phone number. Use 7-15 digits only.")

    while True:
        dob = prompt_non_empty("Date of Birth (YYYY-MM-DD)")
        if is_valid_date(dob):
            break
        print("  [!] Invalid date format. Use YYYY-MM-DD.")

    while True:
        gender = input("Gender (Male/Female/Other): ").strip().capitalize()
        if gender in ("Male", "Female", "Other"):
            break
        print("  [!] Please enter Male, Female, or Other.")

    department_id = choose_department()
    if department_id is None:
        return

    try:
        db.execute(
            """INSERT INTO students (full_name, email, phone, date_of_birth, gender, department_id)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (full_name, email, phone, dob, gender, department_id),
            commit=True,
        )
        print(f"\n[SUCCESS] Student '{full_name}' added successfully.")
    except Exception as e:
        print(f"\n[ERROR] Could not add student: {e}")


def view_all_students():
    print("\n--- All Students ---")
    rows = db.fetchall(
        """SELECT s.student_id, s.full_name, s.email, s.phone, s.date_of_birth,
                  s.gender, d.department_name
           FROM students s
           JOIN departments d ON s.department_id = d.department_id
           ORDER BY s.student_id"""
    )
    if not rows:
        print("No students found.")
        return
    print(f"{'ID':<5}{'Name':<20}{'Email':<28}{'Phone':<14}{'DOB':<12}{'Gender':<8}{'Department'}")
    print("-" * 100)
    for r in rows:
        dob = r["date_of_birth"].strftime("%Y-%m-%d") if r["date_of_birth"] else ""
        print(f"{r['student_id']:<5}{r['full_name']:<20}{r['email']:<28}{r['phone']:<14}"
              f"{dob:<12}{r['gender']:<8}{r['department_name']}")


def search_student():
    print("\n--- Search Student ---")
    term = input("Enter Student ID or Name to search: ").strip()
    if not term:
        print("  [!] Search term cannot be empty.")
        return

    if term.isdigit():
        rows = db.fetchall(
            """SELECT s.*, d.department_name FROM students s
               JOIN departments d ON s.department_id = d.department_id
               WHERE s.student_id = %s""",
            (int(term),),
        )
    else:
        rows = db.fetchall(
            """SELECT s.*, d.department_name FROM students s
               JOIN departments d ON s.department_id = d.department_id
               WHERE s.full_name LIKE %s""",
            (f"%{term}%",),
        )

    if not rows:
        print("No matching students found.")
        return

    for r in rows:
        _print_student_detail(r)


def view_student_details():
    print("\n--- View Student Details ---")
    sid = input("Enter Student ID: ").strip()
    if not sid.isdigit():
        print("  [!] Student ID must be a number.")
        return
    row = db.fetchone(
        """SELECT s.*, d.department_name FROM students s
           JOIN departments d ON s.department_id = d.department_id
           WHERE s.student_id = %s""",
        (int(sid),),
    )
    if not row:
        print("No student found with that ID.")
        return
    _print_student_detail(row)

    # Show enrolled courses + grades as part of the detail view
    enrollments = db.fetchall(
        """SELECT c.course_name, c.course_code, e.enrollment_date, g.marks, g.letter_grade
           FROM enrollments e
           JOIN courses c ON e.course_id = c.course_id
           LEFT JOIN grades g ON g.enrollment_id = e.enrollment_id
           WHERE e.student_id = %s
           ORDER BY e.enrollment_date""",
        (int(sid),),
    )
    if enrollments:
        print("\nEnrolled Courses:")
        for e in enrollments:
            grade_info = f"{e['marks']} ({e['letter_grade']})" if e["marks"] is not None else "Not graded yet"
            print(f"  - {e['course_name']} ({e['course_code']}) | Enrolled: {e['enrollment_date']} | Grade: {grade_info}")
    else:
        print("\nThis student is not enrolled in any courses.")


def _print_student_detail(r):
    dob = r["date_of_birth"].strftime("%Y-%m-%d") if r["date_of_birth"] else ""
    print("-" * 50)
    print(f"Student ID   : {r['student_id']}")
    print(f"Full Name    : {r['full_name']}")
    print(f"Email        : {r['email']}")
    print(f"Phone        : {r['phone']}")
    print(f"Date of Birth: {dob}")
    print(f"Gender       : {r['gender']}")
    print(f"Department   : {r['department_name']}")
    print("-" * 50)


def update_student():
    print("\n--- Update Student ---")
    sid = input("Enter Student ID to update: ").strip()
    if not sid.isdigit():
        print("  [!] Student ID must be a number.")
        return
    existing = db.fetchone("SELECT * FROM students WHERE student_id = %s", (int(sid),))
    if not existing:
        print("No student found with that ID.")
        return

    print("Leave a field blank to keep its current value.")
    print(f"Current Name: {existing['full_name']}")
    full_name = input("New Full Name: ").strip() or existing["full_name"]

    print(f"Current Email: {existing['email']}")
    email = input("New Email: ").strip() or existing["email"]
    if email != existing["email"] and not is_valid_email(email):
        print("  [!] Invalid email format. Update cancelled.")
        return

    print(f"Current Phone: {existing['phone']}")
    phone = input("New Phone: ").strip() or existing["phone"]
    if phone != existing["phone"] and not is_valid_phone(phone):
        print("  [!] Invalid phone format. Update cancelled.")
        return

    print(f"Current DOB: {existing['date_of_birth']}")
    dob_input = input("New Date of Birth (YYYY-MM-DD): ").strip()
    dob = dob_input or str(existing["date_of_birth"])
    if dob_input and not is_valid_date(dob_input):
        print("  [!] Invalid date format. Update cancelled.")
        return

    print(f"Current Gender: {existing['gender']}")
    gender_input = input("New Gender (Male/Female/Other): ").strip().capitalize()
    gender = gender_input if gender_input in ("Male", "Female", "Other") else existing["gender"]

    change_dept = input("Change department? (y/n): ").strip().lower()
    department_id = existing["department_id"]
    if change_dept == "y":
        department_id = choose_department() or existing["department_id"]

    try:
        db.execute(
            """UPDATE students
               SET full_name=%s, email=%s, phone=%s, date_of_birth=%s, gender=%s, department_id=%s
               WHERE student_id=%s""",
            (full_name, email, phone, dob, gender, department_id, int(sid)),
            commit=True,
        )
        print("\n[SUCCESS] Student updated successfully.")
    except Exception as e:
        print(f"\n[ERROR] Could not update student: {e}")


def delete_student():
    print("\n--- Delete Student ---")
    sid = input("Enter Student ID to delete: ").strip()
    if not sid.isdigit():
        print("  [!] Student ID must be a number.")
        return
    existing = db.fetchone("SELECT full_name FROM students WHERE student_id = %s", (int(sid),))
    if not existing:
        print("No student found with that ID.")
        return

    confirm = input(f"Are you sure you want to delete '{existing['full_name']}' (ID {sid})? "
                     f"This also removes their enrollments and grades. (yes/no): ").strip().lower()
    if confirm != "yes":
        print("Deletion cancelled.")
        return

    try:
        db.execute("DELETE FROM students WHERE student_id = %s", (int(sid),), commit=True)
        print("\n[SUCCESS] Student deleted successfully.")
    except Exception as e:
        print(f"\n[ERROR] Could not delete student: {e}")


def student_menu():
    while True:
        print("\n===== STUDENT MANAGEMENT =====")
        print("1. Add Student")
        print("2. View All Students")
        print("3. Search Student (by ID/Name)")
        print("4. View Student Details")
        print("5. Update Student")
        print("6. Delete Student")
        print("0. Back to Main Menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            view_all_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            view_student_details()
        elif choice == "5":
            update_student()
        elif choice == "6":
            delete_student()
        elif choice == "0":
            break
        else:
            print("  [!] Invalid choice. Try again.")
