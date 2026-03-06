from flask import Blueprint, render_template, request, redirect, session, flash, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from db.db import get_db_connection

auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/")
def welcome():
    return render_template("welcome.html")

@auth_bp.route("/register", methods=["GET", "POST"])
def user_register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        password = generate_password_hash(request.form["password"])
        security_question = request.form["security_question"]
        security_answer = request.form["security_answer"]
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (name, email, phone, password, security_question, security_answer) VALUES (%s,%s,%s,%s,%s,%s)", (name, email, phone, password, security_question, security_answer))
        conn.commit()
        cursor.close()
        conn.close()
        flash("Registration successful!", "success")
        return redirect(url_for("auth.user_login"))

    return render_template("user/user_register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def user_login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, password FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session.clear()
            session["user_id"] = user['id']
            session["email"] = email
            session.permanent = True
            return redirect(url_for("booking.passenger_details"))
        else:
            flash("Invalid email or password", "danger")
    return render_template("user/user_login.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.user_login"))

@auth_bp.route("/profile")
def user_profile():
    if "user_id" not in session:
        return redirect(url_for("auth.user_login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    # Get user information
    cursor.execute("SELECT name, email, phone FROM users WHERE id = %s", (session["user_id"],))
    user = cursor.fetchone()

    # Get user's booking history
    cursor.execute("""
        SELECT b.id, b.booking_time, b.total_fare, b.mode,
               COALESCE(v.source, v2.source, v3.source) as source,
               COALESCE(v.destination, v2.destination, v3.destination) as destination,
               COALESCE(v.name, v2.name, v3.name) as vehicle_name, b.status
        FROM bookings b
        LEFT JOIN buses v ON b.vehicle_id = v.id AND b.mode = 'bus'
        LEFT JOIN trains v2 ON b.vehicle_id = v2.id AND b.mode = 'train'
        LEFT JOIN flights v3 ON b.vehicle_id = v3.id AND b.mode = 'flight'
        WHERE b.user_id = %s
        ORDER BY b.booking_time DESC
        LIMIT 10
    """, (session["user_id"],))
    bookings = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("user/user_profile.html", user=user, bookings=bookings)

@auth_bp.route("/forgot_password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form["email"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        if new_password != confirm_password:
            flash("Passwords do not match!", "danger")
            return render_template("user/forgot_password.html")

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        if user:
            hashed_password = generate_password_hash(new_password)
            cursor.execute("UPDATE users SET password=%s WHERE id=%s", (hashed_password, user['id']))
            conn.commit()
            flash("Password reset successful! Please login.", "success")
            return redirect(url_for("auth.user_login"))
        else:
            flash("Email not found!", "danger")
        cursor.close()
        conn.close()
    return render_template("user/forgot_password.html")
