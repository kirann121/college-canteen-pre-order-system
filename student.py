"""
student.py - Student Logic Module for Canteen Web Application.
Handles authentication, self-registration, and menu retrieval for students.
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "data", "students.txt")
MENU_FILE = os.path.join(BASE_DIR, "data", "menu.txt")


def load_students():
    """Reads all student records into a dictionary keyed by uppercase Student ID."""
    students = {}
    if not os.path.exists(STUDENTS_FILE):
        return students

    with open(STUDENTS_FILE, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("|")
            if len(parts) >= 3:
                sid = parts[0].strip().upper()
                name = parts[1].strip()
                pwd = parts[2].strip()
                students[sid] = {"name": name, "password": pwd}
    return students


def register_student(student_id, name, password):
    """
    Registers a new student account.
    Returns (True, message) on success, or (False, error_message).
    """
    sid = student_id.strip().upper()
    sname = name.strip()
    spwd = password.strip()

    if not sid or not sname or not spwd:
        return False, "All fields (Student ID, Name, Password) are required."

    students = load_students()
    if sid in students:
        return False, f"Student ID '{sid}' is already registered."

    with open(STUDENTS_FILE, "a", encoding="utf-8-sig") as f:
        f.write(f"{sid}|{sname}|{spwd}\n")

    return True, f"Registration successful! Welcome, {sname}."


def verify_student_login(student_id, password):
    """
    Verifies student credentials.
    Returns student dict {'id': sid, 'name': name} if valid, else None.
    """
    sid = student_id.strip().upper()
    spwd = password.strip()

    students = load_students()
    if sid in students and students[sid]["password"] == spwd:
        return {"id": sid, "name": students[sid]["name"]}
    return None


def get_menu():
    """Retrieves all food items from menu.txt."""
    menu = []
    if not os.path.exists(MENU_FILE):
        return menu

    with open(MENU_FILE, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("|")
            if len(parts) >= 3:
                try:
                    menu.append({
                        "item_id": parts[0].strip().upper(),
                        "name": parts[1].strip(),
                        "price": float(parts[2].strip())
                    })
                except ValueError:
                    continue
    return menu
