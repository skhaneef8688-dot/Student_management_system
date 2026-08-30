"""
reports.py
----------
Reports & Analytics module. Each function runs a distinct, purposeful
SQL query (JOINs, GROUP BY, HAVING, subqueries, aggregates) to produce
a specific report, as required by the project spec.
"""

from database import db


def report_students_with_courses():
    """Display all students with their enrolled courses (LEFT JOIN so
    students with zero enrollments still appear)."""
    print("\n--- Students and Their Enrolled Courses ---")
    rows = db.fetchall(
        """SELECT s.student_id, s.full_name, c.course_name, c.course_code
           FROM students s
           LEFT JOIN enrollments e ON s.student_id = e.student_id
           LEFT JOIN courses c ON e.course_id = c.course_id
           ORDER BY s.student_id"""
    )
    current_id = None
    for r in rows:
        if r["student_id"] != current_id:
            current_id = r["student_id"]
            print(f"\n{r['student_id']}. {r['full_name']}")
        if r["course_name"]:
            print(f"     - {r['course_name']} ({r['course_code']})")
        else:
            print("     (no courses enrolled)")


def report_students_with_grades():
    """Display all students with their grades (LEFT JOIN so ungraded
    enrollments are still visible)."""
    print("\n--- Students and Their Grades ---")
    rows = db.fetchall(
        """SELECT s.full_name, c.course_name, g.marks, g.letter_grade
           FROM students s
           JOIN enrollments e ON s.student_id = e.student_id
           JOIN courses c ON e.course_id = c.course_id
           LEFT JOIN grades g ON g.enrollment_id = e.enrollment_id
           ORDER BY s.full_name, c.course_name"""
    )
    if not rows:
        print("No enrollment/grade data found.")
        return
    print(f"{'Student':<20}{'Course':<28}{'Marks':<10}{'Grade'}")
    print("-" * 70)
    for r in rows:
        marks = r["marks"] if r["marks"] is not None else "Pending"
        letter = r["letter_grade"] or "-"
        print(f"{r['full_name']:<20}{r['course_name']:<28}{str(marks):<10}{letter}")


def report_average_marks():
    """Calculate each student's average marks using AVG + GROUP BY."""
    print("\n--- Average Marks per Student ---")
    rows = db.fetchall(
        """SELECT s.student_id, s.full_name, ROUND(AVG(g.marks), 2) AS average_marks,
                  COUNT(g.grade_id) AS graded_courses
           FROM students s
           JOIN enrollments e ON s.student_id = e.student_id
           JOIN grades g ON g.enrollment_id = e.enrollment_id
           GROUP BY s.student_id, s.full_name
           ORDER BY average_marks DESC"""
    )
    if not rows:
        print("No graded data found.")
        return
    print(f"{'Student':<22}{'Avg Marks':<12}{'Graded Courses'}")
    print("-" * 50)
    for r in rows:
        print(f"{r['full_name']:<22}{r['average_marks']:<12}{r['graded_courses']}")


def report_top_performers():
    """Find the top-performing students (highest average marks), using a
    subquery-based ranking limited to the top N."""
    print("\n--- Top Performing Students ---")
    limit_raw = input("How many top students to show? (default 3): ").strip()
    limit = int(limit_raw) if limit_raw.isdigit() else 3

    rows = db.fetchall(
        """SELECT s.full_name, ROUND(AVG(g.marks), 2) AS average_marks
           FROM students s
           JOIN enrollments e ON s.student_id = e.student_id
           JOIN grades g ON g.enrollment_id = e.enrollment_id
           GROUP BY s.student_id, s.full_name
           ORDER BY average_marks DESC
           LIMIT %s""",
        (limit,),
    )
    if not rows:
        print("No graded data found.")
        return
    for i, r in enumerate(rows, start=1):
        print(f"  {i}. {r['full_name']} - Average: {r['average_marks']}")


def report_highest_scorer_per_course():
    """Find the highest-scoring student in each course using a correlated
    subquery to match the MAX marks per course."""
    print("\n--- Highest Scoring Student in Each Course ---")
    rows = db.fetchall(
        """SELECT c.course_name, s.full_name, g.marks
           FROM grades g
           JOIN enrollments e ON g.enrollment_id = e.enrollment_id
           JOIN students s ON e.student_id = s.student_id
           JOIN courses c ON e.course_id = c.course_id
           WHERE g.marks = (
               SELECT MAX(g2.marks)
               FROM grades g2
               JOIN enrollments e2 ON g2.enrollment_id = e2.enrollment_id
               WHERE e2.course_id = e.course_id
           )
           ORDER BY c.course_name"""
    )
    if not rows:
        print("No graded data found.")
        return
    for r in rows:
        print(f"  {r['course_name']:<28} -> {r['full_name']} ({r['marks']})")


def report_enrollment_count_per_course():
    """Count students enrolled in each course, using LEFT JOIN + GROUP BY
    so courses with zero enrollments still show a count of 0."""
    print("\n--- Enrollment Count per Course ---")
    rows = db.fetchall(
        """SELECT c.course_name, c.course_code, COUNT(e.enrollment_id) AS total_enrolled
           FROM courses c
           LEFT JOIN enrollments e ON c.course_id = e.course_id
           GROUP BY c.course_id, c.course_name, c.course_code
           ORDER BY total_enrolled DESC"""
    )
    print(f"{'Course':<28}{'Code':<10}{'Enrolled'}")
    print("-" * 50)
    for r in rows:
        print(f"{r['course_name']:<28}{r['course_code']:<10}{r['total_enrolled']}")


def report_unenrolled_students():
    """Find students who are not enrolled in any course, using LEFT JOIN
    with a WHERE ... IS NULL anti-join pattern."""
    print("\n--- Students Not Enrolled in Any Course ---")
    rows = db.fetchall(
        """SELECT s.student_id, s.full_name
           FROM students s
           LEFT JOIN enrollments e ON s.student_id = e.student_id
           WHERE e.enrollment_id IS NULL"""
    )
    if not rows:
        print("Every student is enrolled in at least one course.")
        return
    for r in rows:
        print(f"  {r['student_id']}. {r['full_name']}")


def report_highest_enrollment_courses():
    """Find courses with the highest enrollment, using GROUP BY + HAVING
    to only show courses at or above the maximum enrollment count."""
    print("\n--- Course(s) with the Highest Enrollment ---")
    rows = db.fetchall(
        """SELECT c.course_name, c.course_code, COUNT(e.enrollment_id) AS total_enrolled
           FROM courses c
           JOIN enrollments e ON c.course_id = e.course_id
           GROUP BY c.course_id, c.course_name, c.course_code
           HAVING total_enrolled = (
               SELECT MAX(cnt) FROM (
                   SELECT COUNT(*) AS cnt FROM enrollments GROUP BY course_id
               ) AS course_counts
           )
           ORDER BY c.course_name"""
    )
    if not rows:
        print("No enrollment data found.")
        return
    for r in rows:
        print(f"  {r['course_name']} ({r['course_code']}) - {r['total_enrolled']} students")


def report_department_wise_students():
    """Generate a department-wise student report using GROUP BY on the
    departments table with a LEFT JOIN to include empty departments."""
    print("\n--- Department-wise Student Report ---")
    rows = db.fetchall(
        """SELECT d.department_name, COUNT(s.student_id) AS student_count
           FROM departments d
           LEFT JOIN students s ON d.department_id = s.department_id
           GROUP BY d.department_id, d.department_name
           ORDER BY student_count DESC"""
    )
    print(f"{'Department':<30}{'Student Count'}")
    print("-" * 45)
    for r in rows:
        print(f"{r['department_name']:<30}{r['student_count']}")


def report_full_student_performance():
    """Generate a complete student performance report combining
    department, enrollment count, and average marks per student."""
    print("\n--- Complete Student Performance Report ---")
    rows = db.fetchall(
        """SELECT s.student_id, s.full_name, d.department_name,
                  COUNT(DISTINCT e.enrollment_id) AS total_courses,
                  ROUND(AVG(g.marks), 2) AS average_marks
           FROM students s
           JOIN departments d ON s.department_id = d.department_id
           LEFT JOIN enrollments e ON s.student_id = e.student_id
           LEFT JOIN grades g ON g.enrollment_id = e.enrollment_id
           GROUP BY s.student_id, s.full_name, d.department_name
           ORDER BY average_marks DESC"""
    )
    print(f"{'Student':<20}{'Department':<22}{'Courses':<9}{'Avg Marks'}")
    print("-" * 65)
    for r in rows:
        avg = r["average_marks"] if r["average_marks"] is not None else "N/A"
        print(f"{r['full_name']:<20}{r['department_name']:<22}{r['total_courses']:<9}{avg}")


def reports_menu():
    while True:
        print("\n===== REPORTS & ANALYTICS =====")
        print("1.  Students with Enrolled Courses")
        print("2.  Students with Grades")
        print("3.  Average Marks per Student")
        print("4.  Top-Performing Students")
        print("5.  Highest Scorer in Each Course")
        print("6.  Enrollment Count per Course")
        print("7.  Students Not Enrolled in Any Course")
        print("8.  Course(s) with Highest Enrollment")
        print("9.  Department-wise Student Report")
        print("10. Complete Student Performance Report")
        print("0.  Back to Main Menu")
        choice = input("Enter choice: ").strip()

        actions = {
            "1": report_students_with_courses,
            "2": report_students_with_grades,
            "3": report_average_marks,
            "4": report_top_performers,
            "5": report_highest_scorer_per_course,
            "6": report_enrollment_count_per_course,
            "7": report_unenrolled_students,
            "8": report_highest_enrollment_courses,
            "9": report_department_wise_students,
            "10": report_full_student_performance,
        }

        if choice == "0":
            break
        elif choice in actions:
            actions[choice]()
        else:
            print("  [!] Invalid choice. Try again.")
