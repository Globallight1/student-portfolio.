import os
from dotenv import load_dotenv

load_dotenv()
from flask import Flask, render_template, request, redirect, url_for, flash
from db import get_db_connection

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

@app.route("/")
def home():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM students LIMIT 1")
    student = cursor.fetchone()

    skills = []
    projects = []

    if student:
        cursor.execute(
            "SELECT * FROM skills WHERE student_id = %s",
            (student["id"],)
        )
        skills = cursor.fetchall()

        cursor.execute(
            "SELECT * FROM projects WHERE student_id = %s",
            (student["id"],)
        )
        projects = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        student=student,
        skills=skills,
        projects=projects
    )

@app.route("/contact", methods=["POST"])
def contact():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    message = request.form.get("message", "").strip()

    if not name or not email or not message:
        return "Please fill in all fields.", 400

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO contact (name, email, message) VALUES (%s, %s, %s)",
        (name, email, message)
    )

    connection.commit()

    cursor.close()
    connection.close()

    flash("Your message has been sent successfully!", "success")
    return redirect(url_for("home"))



if __name__ == "__main__":
    app.run(debug=True, port=5001)
