"""
course.py
---------
Course Management module: add, view, update, and delete courses.
"""

from database import db
from student import choose_department, prompt_non_empty


def add_course():
    print("\n--- Add New Course ---")
    course_name = prompt_non_empty("Course Name")

    while True:
        course_code = prompt_non_empty("Course Code (e.g., CS101)").upper()
        existing = db.fetchone("SELECT course_id FROM courses WHERE course_code = %s", (course_code,))
        if existing:
            print("  [!] A course with this code already exists.")
            continue
        break

    while True:
        credits_raw = input("Credits (1-10): ").strip()
        if credits_raw.isdigit() and 1 <= int(credits_raw) <= 10:
            credits = int(credits_raw)
            break
        print("  [!] Credits must be a whole number between 1 and 10.")

    department_id = choose_department()
    if department_id is None:
        return

    try:
        db.execute(
            """INSERT INTO courses (course_name, course_code, credits, department_id)
               VALUES (%s, %s, %s, %s)""",
            (course_name, course_code, credits, department_id),
            commit=True,
        )
        print(f"\n[SUCCESS] Course '{course_name}' ({course_code}) added successfully.")
    except Exception as e:
        print(f"\n[ERROR] Could not add course: {e}")


def view_courses():
    print("\n--- All Courses ---")
    rows = db.fetchall(
        """SELECT c.course_id, c.course_name, c.course_code, c.credits, d.department_name
           FROM courses c
           JOIN departments d ON c.department_id = d.department_id
           ORDER BY c.course_id"""
    )
    if not rows:
        print("No courses found.")
        return
    print(f"{'ID':<5}{'Code':<10}{'Course Name':<30}{'Credits':<9}{'Department'}")
    print("-" * 80)
    for r in rows:
        print(f"{r['course_id']:<5}{r['course_code']:<10}{r['course_name']:<30}{r['credits']:<9}{r['department_name']}")


def update_course():
    print("\n--- Update Course ---")
    cid = input("Enter Course ID to update: ").strip()
    if not cid.isdigit():
        print("  [!] Course ID must be a number.")
        return
    existing = db.fetchone("SELECT * FROM courses WHERE course_id = %s", (int(cid),))
    if not existing:
        print("No course found with that ID.")
        return

    print("Leave a field blank to keep its current value.")
    print(f"Current Name: {existing['course_name']}")
    course_name = input("New Course Name: ").strip() or existing["course_name"]

    print(f"Current Code: {existing['course_code']}")
    course_code = (input("New Course Code: ").strip() or existing["course_code"]).upper()

    print(f"Current Credits: {existing['credits']}")
    credits_raw = input("New Credits (1-10): ").strip()
    if credits_raw:
        if not (credits_raw.isdigit() and 1 <= int(credits_raw) <= 10):
            print("  [!] Invalid credits value. Update cancelled.")
            return
        credits = int(credits_raw)
    else:
        credits = existing["credits"]

    change_dept = input("Change department? (y/n): ").strip().lower()
    department_id = existing["department_id"]
    if change_dept == "y":
        department_id = choose_department() or existing["department_id"]

    try:
        db.execute(
            """UPDATE courses SET course_name=%s, course_code=%s, credits=%s, department_id=%s
               WHERE course_id=%s""",
            (course_name, course_code, credits, department_id, int(cid)),
            commit=True,
        )
        print("\n[SUCCESS] Course updated successfully.")
    except Exception as e:
        print(f"\n[ERROR] Could not update course: {e}")


def delete_course():
    print("\n--- Delete Course ---")
    cid = input("Enter Course ID to delete: ").strip()
    if not cid.isdigit():
        print("  [!] Course ID must be a number.")
        return
    existing = db.fetchone("SELECT course_name FROM courses WHERE course_id = %s", (int(cid),))
    if not existing:
        print("No course found with that ID.")
        return

    confirm = input(f"Are you sure you want to delete '{existing['course_name']}' (ID {cid})? "
                     f"This also removes related enrollments and grades. (yes/no): ").strip().lower()
    if confirm != "yes":
        print("Deletion cancelled.")
        return

    try:
        db.execute("DELETE FROM courses WHERE course_id = %s", (int(cid),), commit=True)
        print("\n[SUCCESS] Course deleted successfully.")
    except Exception as e:
        print(f"\n[ERROR] Could not delete course: {e}")


def course_menu():
    while True:
        print("\n===== COURSE MANAGEMENT =====")
        print("1. Add Course")
        print("2. View Courses")
        print("3. Update Course")
        print("4. Delete Course")
        print("0. Back to Main Menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_course()
        elif choice == "2":
            view_courses()
        elif choice == "3":
            update_course()
        elif choice == "4":
            delete_course()
        elif choice == "0":
            break
        else:
            print("  [!] Invalid choice. Try again.")
