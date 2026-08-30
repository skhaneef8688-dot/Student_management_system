"""
main.py
-------
Entry point for the Student Management System.
Presents the top-level menu and delegates to each module.
"""

from database import db
from student import student_menu
from course import course_menu
from enrollment import enrollment_menu
from grade import grade_menu
from reports import reports_menu


def main_menu():
    print("=" * 55)
    print("        STUDENT MANAGEMENT SYSTEM")
    print("=" * 55)

    while True:
        print("\n===== MAIN MENU =====")
        print("1. Student Management")
        print("2. Course Management")
        print("3. Enrollment Management")
        print("4. Grade Management")
        print("5. Reports & Analytics")
        print("0. Exit")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            student_menu()
        elif choice == "2":
            course_menu()
        elif choice == "3":
            enrollment_menu()
        elif choice == "4":
            grade_menu()
        elif choice == "5":
            reports_menu()
        elif choice == "0":
            print("\nClosing database connection. Goodbye!")
            break
        else:
            print("  [!] Invalid choice. Please select a valid menu option.")


if __name__ == "__main__":
    db.connect()
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Exiting...")
    except Exception as e:
        print(f"\n[UNEXPECTED ERROR] {e}")
    finally:
        db.close()
