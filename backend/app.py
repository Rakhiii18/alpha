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


def respond(success, message, status=200, **extra):
    if is_ajax_request():
        result = {
            "success": success,
            "message": message
        }
        result.update(extra)
        return jsonify(result), status

    flash(message)
    return redirect(url_for("home"))


def require_role(role):
    return session.get("user_id") and session.get("role") == role


@app.route("/")
def home():
    return render_template("index.html")


# ---------------- CUSTOMER REGISTRATION ----------------

@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm = request.form.get("confirm_password", "")

    if not all([name, email, password, confirm]):
        return respond(False, "Please fill in all fields.", 400)

    if password != confirm:
        return respond(False, "Passwords do not match.", 400)

    if len(password) < 8:
        return respond(False, "Password must contain at least 8 characters.", 400)

    conn = get_db_connection()

    try:
        conn.execute(
            """
            INSERT INTO users (name, email, password, role)
            VALUES (?, ?, ?, 'customer')
            """,
            (name, email, generate_password_hash(password))
        )
        conn.commit()
        return respond(True, "Account created successfully! Please log in.")

    except sqlite3.IntegrityError:
        return respond(False, "This email is already registered.", 409)

    finally:
        conn.close()


# ---------------- PHOTOGRAPHER / STUDIO REGISTRATION ----------------

@app.route("/photographer/register", methods=["GET", "POST"])
def photographer_register():
    if request.method == "GET":
        return render_template("photographer-register.html")
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm = request.form.get("confirm_password", "")

    account_type = request.form.get("account_type", "").strip().lower()
    studio_name = request.form.get("studio_name", "").strip()
    specialization = request.form.get("specialization", "").strip()
    experience = request.form.get("experience", "").strip()
    bio = request.form.get("bio", "").strip()
    portfolio_url = request.form.get("portfolio_url", "").strip()

    if not all([name, email, password, confirm, account_type, specialization]):
        return respond(False, "Please fill in all required fields.", 400)

    if account_type not in ["individual", "studio"]:
        return respond(False, "Choose a valid account type.", 400)

    if account_type == "studio" and not studio_name:
        return respond(False, "Please enter your studio name.", 400)

    if password != confirm:
        return respond(False, "Passwords do not match.", 400)

    if len(password) < 8:
        return respond(False, "Password must contain at least 8 characters.", 400)

    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """
            INSERT INTO users (name, email, password, role)
            VALUES (?, ?, ?, 'photographer')
            """,
            (name, email, generate_password_hash(password))
        )

        user_id = cursor.lastrowid

        conn.execute(
            """
            INSERT INTO photographers (
                user_id, account_type, studio_name,
                specialization, experience, bio, portfolio_url
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id, account_type, studio_name,
                specialization, experience, bio, portfolio_url
            )
        )

        conn.commit()

        return respond(
            True,
            "Registration submitted! Your photographer account is pending approval."
        )

    except sqlite3.IntegrityError:
        conn.rollback()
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

        if not user or not check_password_hash(user["password"], password):
            return respond(False, "Invalid email or password.", 401)

        role = user["role"]

        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["role"] = role

        if role == "photographer":
            photographer = conn.execute(
                """
                SELECT approval_status
                FROM photographers
                WHERE user_id = ?
                """,
                (user["id"],)
            ).fetchone()

            status = photographer["approval_status"] if photographer else "Pending"

            session["photographer_status"] = status

            if status != "Approved":
                return respond(
                    True,
                    "Login successful. Your photographer account is awaiting approval.",
                    role=role,
                    approval_status=status
                )

        return respond(
            True,
            "Welcome back, " + user["name"] + "!",
            role=role
        )

    finally:
        conn.close()


# ---------------- CUSTOMER BOOKING ----------------

@app.route("/book", methods=["POST"])
def book():
    if not require_role("customer"):
        return respond(False, "Please log in with a customer account to book.", 401)

    service = request.form.get("service", "").strip()
    booking_date = request.form.get("date", "").strip()
    booking_time = request.form.get("time", "").strip()
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()

    if not all([service, booking_date, booking_time, name, email]):
        return respond(False, "Please fill in all booking details.", 400)

    try:
        selected_date = date.fromisoformat(booking_date)
    except ValueError:
        return respond(False, "Please select a valid date.", 400)

    if selected_date < date.today():
        return respond(False, "You cannot book a date in the past.", 400)

    conn = get_db_connection()

    try:
        conn.execute(
            """
            INSERT INTO bookings (
                user_id, service, booking_date, booking_time,
                customer_name, customer_email
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_id"], service, booking_date,
                booking_time, name, email
            )
        )

        conn.commit()
        return respond(True, "Your booking has been submitted successfully!")

    finally:
        conn.close()

@app.route("/my-bookings-page")
def my_bookings_page():
    if not require_role("customer"):
        return redirect(url_for("home"))

    return render_template("my-bookings.html")
# ---------------- CUSTOMER BOOKING HISTORY ----------------

@app.route("/my-bookings", methods=["GET"])
def my_bookings():
    if not require_role("customer"):
        return jsonify({
            "success": False,
            "message": "Please log in with your customer account."
        }), 401

    conn = get_db_connection()

    try:
        bookings = conn.execute(
            """
            SELECT id, service, booking_date, booking_time,
                   status, customer_name, customer_email
            FROM bookings
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (session["user_id"],)
        ).fetchall()

        return jsonify({
            "success": True,
            "bookings": [dict(row) for row in bookings]
        })

    finally:
        conn.close()


# ---------------- PHOTOGRAPHER BOOKING REQUESTS ----------------

@app.route("/photographer/bookings", methods=["GET"])
def photographer_bookings():
    if not require_role("photographer"):
        return jsonify({
            "success": False,
            "message": "Photographer login required."
        }), 401

    conn = get_db_connection()

    try:
        photographer = conn.execute(
            """
            SELECT id, approval_status
            FROM photographers
            WHERE user_id = ?
            """,
            (session["user_id"],)
        ).fetchone()

        if not photographer or photographer["approval_status"] != "Approved":
            return jsonify({
                "success": False,
                "message": "Your photographer account is not approved yet."
            }), 403

        bookings = conn.execute(
            """
            SELECT id, service, booking_date, booking_time,
                   customer_name, customer_email, status
            FROM bookings
            WHERE photographer_id = ?
            ORDER BY id DESC
            """,
            (photographer["id"],)
        ).fetchall()

        return jsonify({
            "success": True,
            "bookings": [dict(row) for row in bookings]
        })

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