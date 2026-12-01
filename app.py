
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "devopsify-development-key"

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "students.db"


# Connect to SQLite database
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database and student table
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            department TEXT NOT NULL,
            registration_number TEXT NOT NULL UNIQUE
        )
    """)

    conn.commit()
    conn.close()


# Home page: display students
@app.route("/")
def index():
    conn = get_db_connection()

    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        students=students,
        total_students=total_students
    )


# Add student
@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        registration_number = request.form.get(
            "registration_number", ""
        ).strip()

        if not all([name, email, department, registration_number]):
            flash("All fields are required.", "error")
            return redirect(url_for("add_student"))

        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO students
                (name, email, department, registration_number)
                VALUES (?, ?, ?, ?)
            """, (name, email, department, registration_number))

            conn.commit()
            flash("Student added successfully!", "success")

        except sqlite3.IntegrityError:
            flash("Email or registration number already exists.", "error")

        finally:
            conn.close()

        return redirect(url_for("index"))

    return render_template("add_student.html")


# Edit student
@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    if student is None:
        conn.close()
        return "Student not found", 404

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        registration_number = request.form.get(
            "registration_number", ""
        ).strip()

        if not all([name, email, department, registration_number]):
            conn.close()
            flash("All fields are required.", "error")
            return redirect(url_for("edit_student", student_id=student_id))

        try:
            conn.execute("""
                UPDATE students
                SET name = ?, email = ?, department = ?,
                    registration_number = ?
                WHERE id = ?
            """, (
                name, email, department,
                registration_number, student_id
            ))

            conn.commit()
            flash("Student updated successfully!", "success")

        except sqlite3.IntegrityError:
            flash("Email or registration number already exists.", "error")

        finally:
            conn.close()

        return redirect(url_for("index"))

    conn.close()
    return render_template("edit_student.html", student=student)


# Delete student
@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    flash("Student deleted successfully!", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
