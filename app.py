import json
import os
import re
from flask import Flask, redirect, render_template, request, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "students.json")

app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "templates"))


def roll_sort_key(student):
    roll = str(student.get("roll", "")).strip()
    parts = re.split(r"(\d+)", roll.lower())
    return [int(p) if p.isdigit() else p for p in parts]


def load_students():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            if not isinstance(data, list):
                return []
            return sorted(data, key=roll_sort_key)
    except (json.JSONDecodeError, OSError):
        return []


def save_students(students):
    sorted_students = sorted(students, key=roll_sort_key)
    tmp_file = f"{DATA_FILE}.tmp"
    with open(tmp_file, "w", encoding="utf-8") as file:
        json.dump(sorted_students, file, indent=4)
    os.replace(tmp_file, DATA_FILE)


@app.route("/")
@app.route("/students")
def students_page():
    students = load_students()
    search_roll = request.args.get("search_roll", "").strip()
    edit_roll = request.args.get("edit_roll", "").strip()
    message = request.args.get("msg", "")
    error = request.args.get("err", "")

    if search_roll:
        q = search_roll.lower()
        filtered_students = [
            s for s in students if q in str(s.get("roll", "")).strip().lower()
        ]
    else:
        filtered_students = students

    edit_student = None
    if edit_roll:
        for s in students:
            if str(s.get("roll", "")).strip() == edit_roll:
                edit_student = s
                break

    return render_template(
        "students.html",
        students=filtered_students,
        search_roll=search_roll,
        edit_student=edit_student,
        message=message,
        error=error,
    )


@app.route("/add", methods=["POST"])
def add_student():
    name = request.form.get("name", "").strip()
    roll = request.form.get("roll", "").strip()
    age = request.form.get("age", "").strip()

    if not name or not roll or not age:
        return redirect(url_for("students_page", err="All fields are required!"))

    students = load_students()
    if any(str(s.get("roll", "")).strip().lower() == roll.lower() for s in students):
        return redirect(url_for("students_page", err="Roll Number already exists!"))

    students.append({"name": name, "roll": roll, "age": age})
    save_students(students)
    return redirect(
        url_for("students_page", msg="Student Added & Sorted by Roll Number!")
    )


@app.route("/update/<roll>", methods=["POST"])
def update_student(roll):
    name = request.form.get("name", "").strip()
    age = request.form.get("age", "").strip()

    if not name or not age:
        return redirect(url_for("students_page", err="Name and Age are required!"))

    students = load_students()
    for student in students:
        if str(student.get("roll", "")).strip() == roll.strip():
            student["name"] = name
            student["age"] = age
            save_students(students)
            return redirect(url_for("students_page", msg="Student Updated Successfully!"))

    return redirect(url_for("students_page", err="Student Not Found!"))


@app.route("/delete/<roll>", methods=["POST"])
def delete_student(roll):
    students = load_students()
    updated = [s for s in students if str(s.get("roll", "")).strip() != roll.strip()]

    if len(updated) == len(students):
        return redirect(url_for("students_page", err="Student Not Found!"))

    save_students(updated)
    return redirect(url_for("students_page", msg="Student Deleted Successfully!"))


if __name__ == "__main__":
    app.run(debug=True)