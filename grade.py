"""
grade.py
--------
Grade Management module: add/update marks for enrollments, view grades,
compute averages, and assign letter grades based on marks.
"""

from database import db


def marks_to_letter(marks):
    """Standard marks-to-letter-grade scale used across the system."""
    marks = float(marks)
    if marks >= 90:
        return "A"
    elif marks >= 75:
        return "B"
    elif marks >= 60:
        return "C"
    elif marks >= 40:
        return "D"
    else:
        return "F"


def _get_enrollment(enrollment_id):
    return db.fetchone(
        """SELECT e.enrollment_id, s.full_name, c.course_name
           FROM enrollments e
           JOIN students s ON e.student_id = s.student_id
           JOIN courses c ON e.course_id = c.course_id
           WHERE e.enrollment_id = %s""",
        (enrollment_id,),
    )


def add_grade():
    print("\n--- Add Grade for an Enrollment ---")
    print("Tip: use 'View a Student's Enrollments' (Enrollment menu) to find the Enrollment ID.")
    eid_raw = input("Enter Enrollment ID: ").strip()
    if not eid_raw.isdigit():
        print("  [!] Enrollment ID must be a number.")
        return
    eid = int(eid_raw)

    enrollment = _get_enrollment(eid)
    if not enrollment:
        print("No enrollment found with that ID.")
        return

    existing_grade = db.fetchone("SELECT grade_id FROM grades WHERE enrollment_id = %s", (eid,))
    if existing_grade:
        print("  [!] This enrollment already has a grade. Use 'Update Grade' instead.")
        return

    while True:
        marks_raw = input("Enter marks (0-100): ").strip()
        try:
            marks = float(marks_raw)
            if 0 <= marks <= 100:
                break
            print("  [!] Marks must be between 0 and 100.")
        except ValueError:
            print("  [!] Marks must be a number.")

    letter_grade = marks_to_letter(marks)

    try:
        db.execute(
            "INSERT INTO grades (enrollment_id, marks, letter_grade) VALUES (%s, %s, %s)",
            (eid, marks, letter_grade),
            commit=True,
        )
        print(f"\n[SUCCESS] Grade added: {enrollment['full_name']} - {enrollment['course_name']} "
              f"-> {marks} ({letter_grade})")
    except Exception as e:
        print(f"\n[ERROR] Could not add grade: {e}")


def update_grade():
    print("\n--- Update Grade ---")
    eid_raw = input("Enter Enrollment ID: ").strip()
    if not eid_raw.isdigit():
        print("  [!] Enrollment ID must be a number.")
        return
    eid = int(eid_raw)

    enrollment = _get_enrollment(eid)
    if not enrollment:
        print("No enrollment found with that ID.")
        return

    existing_grade = db.fetchone("SELECT * FROM grades WHERE enrollment_id = %s", (eid,))
    if not existing_grade:
        print("  [!] No grade exists for this enrollment yet. Use 'Add Grade' instead.")
        return

    print(f"Current marks: {existing_grade['marks']} ({existing_grade['letter_grade']})")
    while True:
        marks_raw = input("Enter new marks (0-100): ").strip()
        try:
            marks = float(marks_raw)
            if 0 <= marks <= 100:
                break
            print("  [!] Marks must be between 0 and 100.")
        except ValueError:
            print("  [!] Marks must be a number.")

    letter_grade = marks_to_letter(marks)

    try:
        db.execute(
            "UPDATE grades SET marks=%s, letter_grade=%s WHERE enrollment_id=%s",
            (marks, letter_grade, eid),
            commit=True,
        )
        print(f"\n[SUCCESS] Grade updated: {enrollment['full_name']} - {enrollment['course_name']} "
              f"-> {marks} ({letter_grade})")
    except Exception as e:
        print(f"\n[ERROR] Could not update grade: {e}")


def view_grades():
    print("\n--- View Grades ---")
    print("1. All grades")
    print("2. Grades for a specific student")
    sub = input("Choose an option: ").strip()

    if sub == "2":
        sid_raw = input("Enter Student ID: ").strip()
        if not sid_raw.isdigit():
            print("  [!] Student ID must be a number.")
            return
        rows = db.fetchall(
            """SELECT s.full_name, c.course_name, c.course_code, g.marks, g.letter_grade
               FROM grades g
               JOIN enrollments e ON g.enrollment_id = e.enrollment_id
               JOIN students s ON e.student_id = s.student_id
               JOIN courses c ON e.course_id = c.course_id
               WHERE s.student_id = %s
               ORDER BY c.course_name""",
            (int(sid_raw),),
        )
    else:
        rows = db.fetchall(
            """SELECT s.full_name, c.course_name, c.course_code, g.marks, g.letter_grade
               FROM grades g
               JOIN enrollments e ON g.enrollment_id = e.enrollment_id
               JOIN students s ON e.student_id = s.student_id
               JOIN courses c ON e.course_id = c.course_id
               ORDER BY s.full_name, c.course_name"""
        )

    if not rows:
        print("No grades found.")
        return

    print(f"{'Student':<20}{'Course':<28}{'Code':<10}{'Marks':<8}{'Grade'}")
    print("-" * 80)
    for r in rows:
        print(f"{r['full_name']:<20}{r['course_name']:<28}{r['course_code']:<10}{r['marks']:<8}{r['letter_grade']}")


def student_performance():
    print("\n--- Student Performance Summary ---")
    sid_raw = input("Enter Student ID: ").strip()
    if not sid_raw.isdigit():
        print("  [!] Student ID must be a number.")
        return
    sid = int(sid_raw)

    student = db.fetchone("SELECT full_name FROM students WHERE student_id = %s", (sid,))
    if not student:
        print("No student found with that ID.")
        return

    summary = db.fetchone(
        """SELECT COUNT(g.grade_id) AS graded_courses,
                  AVG(g.marks) AS average_marks,
                  MAX(g.marks) AS highest_marks,
                  MIN(g.marks) AS lowest_marks
           FROM grades g
           JOIN enrollments e ON g.enrollment_id = e.enrollment_id
           WHERE e.student_id = %s""",
        (sid,),
    )

    total_enrollments = db.fetchone(
        "SELECT COUNT(*) AS total FROM enrollments WHERE student_id = %s", (sid,)
    )["total"]

    print(f"\nPerformance Report for {student['full_name']} (ID {sid})")
    print("-" * 50)
    print(f"Total Enrollments : {total_enrollments}")
    print(f"Graded Courses    : {summary['graded_courses']}")

    if summary["graded_courses"]:
        avg = float(summary["average_marks"])
        print(f"Average Marks     : {avg:.2f}")
        print(f"Overall Grade     : {marks_to_letter(avg)}")
        print(f"Highest Marks     : {summary['highest_marks']}")
        print(f"Lowest Marks      : {summary['lowest_marks']}")
    else:
        print("No grades recorded yet for this student.")


def grade_menu():
    while True:
        print("\n===== GRADE MANAGEMENT =====")
        print("1. Add Grade")
        print("2. Update Grade")
        print("3. View Grades")
        print("4. Student Performance Summary (average, highest, lowest)")
        print("0. Back to Main Menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_grade()
        elif choice == "2":
            update_grade()
        elif choice == "3":
            view_grades()
        elif choice == "4":
            student_performance()
        elif choice == "0":
            break
        else:
            print("  [!] Invalid choice. Try again.")
