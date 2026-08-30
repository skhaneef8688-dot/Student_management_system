"""
enrollment.py
-------------
Enrollment Management module: enroll students in courses, view
enrollments (per student / per course), and remove enrollments.
Implements the many-to-many relationship between students and courses.
"""

from database import db


def _student_exists(student_id):
    return db.fetchone("SELECT student_id FROM students WHERE student_id = %s", (student_id,)) is not None


def _course_exists(course_id):
    return db.fetchone("SELECT course_id FROM courses WHERE course_id = %s", (course_id,)) is not None


def enroll_student():
    print("\n--- Enroll Student in a Course ---")
    sid_raw = input("Enter Student ID: ").strip()
    if not sid_raw.isdigit() or not _student_exists(int(sid_raw)):
        print("  [!] Invalid Student ID.")
        return
    sid = int(sid_raw)

    cid_raw = input("Enter Course ID: ").strip()
    if not cid_raw.isdigit() or not _course_exists(int(cid_raw)):
        print("  [!] Invalid Course ID.")
        return
    cid = int(cid_raw)

    already = db.fetchone(
        "SELECT enrollment_id FROM enrollments WHERE student_id=%s AND course_id=%s", (sid, cid)
    )
    if already:
        print("  [!] This student is already enrolled in this course.")
        return

    try:
        db.execute(
            "INSERT INTO enrollments (student_id, course_id) VALUES (%s, %s)",
            (sid, cid),
            commit=True,
        )
        print("\n[SUCCESS] Student enrolled successfully.")
    except Exception as e:
        print(f"\n[ERROR] Could not enroll student: {e}")


def view_student_enrollments():
    print("\n--- View a Student's Enrollments ---")
    sid_raw = input("Enter Student ID: ").strip()
    if not sid_raw.isdigit() or not _student_exists(int(sid_raw)):
        print("  [!] Invalid Student ID.")
        return

    rows = db.fetchall(
        """SELECT e.enrollment_id, c.course_name, c.course_code, e.enrollment_date
           FROM enrollments e
           JOIN courses c ON e.course_id = c.course_id
           WHERE e.student_id = %s
           ORDER BY e.enrollment_date""",
        (int(sid_raw),),
    )
    if not rows:
        print("This student has no enrollments.")
        return
    print(f"{'Enroll ID':<12}{'Course Code':<14}{'Course Name':<30}{'Enrolled On'}")
    print("-" * 75)
    for r in rows:
        print(f"{r['enrollment_id']:<12}{r['course_code']:<14}{r['course_name']:<30}{r['enrollment_date']}")


def view_course_enrollments():
    print("\n--- View Students Enrolled in a Course ---")
    cid_raw = input("Enter Course ID: ").strip()
    if not cid_raw.isdigit() or not _course_exists(int(cid_raw)):
        print("  [!] Invalid Course ID.")
        return

    rows = db.fetchall(
        """SELECT e.enrollment_id, s.student_id, s.full_name, e.enrollment_date
           FROM enrollments e
           JOIN students s ON e.student_id = s.student_id
           WHERE e.course_id = %s
           ORDER BY s.full_name""",
        (int(cid_raw),),
    )
    if not rows:
        print("No students are enrolled in this course.")
        return
    print(f"{'Enroll ID':<12}{'Student ID':<12}{'Name':<25}{'Enrolled On'}")
    print("-" * 65)
    for r in rows:
        print(f"{r['enrollment_id']:<12}{r['student_id']:<12}{r['full_name']:<25}{r['enrollment_date']}")


def remove_enrollment():
    print("\n--- Remove Enrollment ---")
    eid_raw = input("Enter Enrollment ID to remove: ").strip()
    if not eid_raw.isdigit():
        print("  [!] Enrollment ID must be a number.")
        return
    eid = int(eid_raw)

    existing = db.fetchone(
        """SELECT e.enrollment_id, s.full_name, c.course_name
           FROM enrollments e
           JOIN students s ON e.student_id = s.student_id
           JOIN courses c ON e.course_id = c.course_id
           WHERE e.enrollment_id = %s""",
        (eid,),
    )
    if not existing:
        print("No enrollment found with that ID.")
        return

    confirm = input(f"Remove enrollment of '{existing['full_name']}' from "
                     f"'{existing['course_name']}'? This also deletes any associated grade. (yes/no): ").strip().lower()
    if confirm != "yes":
        print("Removal cancelled.")
        return

    try:
        db.execute("DELETE FROM enrollments WHERE enrollment_id = %s", (eid,), commit=True)
        print("\n[SUCCESS] Enrollment removed successfully.")
    except Exception as e:
        print(f"\n[ERROR] Could not remove enrollment: {e}")


def enrollment_menu():
    while True:
        print("\n===== ENROLLMENT MANAGEMENT =====")
        print("1. Enroll Student in a Course")
        print("2. View a Student's Enrollments")
        print("3. View Students Enrolled in a Course")
        print("4. Remove Enrollment")
        print("0. Back to Main Menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            enroll_student()
        elif choice == "2":
            view_student_enrollments()
        elif choice == "3":
            view_course_enrollments()
        elif choice == "4":
            remove_enrollment()
        elif choice == "0":
            break
        else:
            print("  [!] Invalid choice. Try again.")
