from flask import (
    Flask, render_template, request, redirect,
    url_for, session, jsonify, flash
)
from database import create_tables, get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date
import sqlite3
import os

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "capturemoments-local-development-key"
)

create_tables()


def is_ajax_request():
    return request.headers.get("X-Requested-With") == "XMLHttpRequest"


def respond(success, message, status=200):
    if is_ajax_request():
        return jsonify({
            "success": success,
            "message": message
        }), status

    flash(message)
    return redirect(url_for("home"))


@app.route("/")
def home():
    return render_template("index.html")


# ---------------- REGISTER ----------------

@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not all([name, email, password, confirm_password]):
        return respond(False, "Please fill in all fields.", 400)

    if password != confirm_password:
        return respond(False, "Passwords do not match.", 400)

    if len(password) < 8:
        return respond(
            False,
            "Password must contain at least 8 characters.",
            400
        )

    conn = get_db_connection()

    try:
        conn.execute(
            """
            INSERT INTO users (name, email, password)
            VALUES (?, ?, ?)
            """,
            (name, email, generate_password_hash(password))
        )
        conn.commit()

        return respond(
            True,
            "Account created successfully! Please log in."
        )

    except sqlite3.IntegrityError:
        return respond(False, "This email is already registered.", 409)

    finally:
        conn.close()


# ---------------- LOGIN ----------------

@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not email or not password:
        return respond(False, "Please enter email and password.", 400)

    conn = get_db_connection()

    try:
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()
    finally:
        conn.close()

    if user and check_password_hash(user["password"], password):
        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]

        return respond(
            True,
            "Welcome back, " + user["name"] + "!"
        )

    return respond(False, "Invalid email or password.", 401)


# ---------------- BOOKING ----------------

@app.route("/book", methods=["POST"])
def book():
    if "user_id" not in session:
        return respond(
            False,
            "Please log in before booking.",
            401
        )

    service = request.form.get("service", "").strip()
    booking_date = request.form.get("date", "").strip()
    booking_time = request.form.get("time", "").strip()
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()

    if not all([
        service, booking_date, booking_time, name, email
    ]):
        return respond(
            False,
            "Please fill in all booking details.",
            400
        )

    try:
        selected_date = date.fromisoformat(booking_date)
    except ValueError:
        return respond(False, "Please select a valid date.", 400)

    if selected_date < date.today():
        return respond(
            False,
            "You cannot book a date in the past.",
            400
        )

    conn = get_db_connection()

    try:
        conn.execute(
            """
            INSERT INTO bookings (
                user_id,
                service,
                booking_date,
                booking_time,
                customer_name,
                customer_email
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_id"],
                service,
                booking_date,
                booking_time,
                name,
                email
            )
        )

        conn.commit()

        return respond(
            True,
            "Your booking has been submitted successfully!"
        )

    finally:
        conn.close()


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():
    session.clear()

    if is_ajax_request():
        return jsonify({
            "success": True,
            "message": "You have logged out."
        })

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)