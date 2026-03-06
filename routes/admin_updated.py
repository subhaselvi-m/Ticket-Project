import json
from flask import Blueprint, render_template, request, redirect, session, flash, url_for
from db.db import get_db_connection
from utils import admin_required, predict_fare

admin_bp = Blueprint('admin', __name__)

@admin_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Hardcoded admin credentials
        if username == "admin" and password == "admin123":
            session.clear()
            session["admin"] = True
            session.permanent = True
            return redirect(url_for("admin.admin_dashboard"))
        else:
            flash("Invalid username or password", "danger")
    return render_template("admin/admin_login.html")

@admin_bp.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings ORDER BY booking_time DESC LIMIT 50")
    bookings = cursor.fetchall()

    # Get total revenue
    cursor.execute("SELECT SUM(total_fare) as total_revenue FROM bookings")
    total_revenue_row = cursor.fetchone()
    total_revenue = total_revenue_row['total_revenue'] if total_revenue_row['total_revenue'] else 0

    # Get quarterly revenue for current year (Q1, Q2, Q3, Q4)
    cursor.execute("""
        SELECT 
            QUARTER(booking_time) as quarter,
            SUM(total_fare) as revenue
        FROM bookings
        WHERE YEAR(booking_time) = YEAR(CURRENT_DATE)
        GROUP BY QUARTER(booking_time)
        ORDER BY quarter
    """)
    quarterly_results = cursor.fetchall()
    
    # Initialize quarterly revenue dict
    quarterly_data = {1: 0, 2: 0, 3: 0, 4: 0}
    for row in quarterly_results:
        quarterly_data[row['quarter']] = row['revenue'] if row['revenue'] else 0
    
    q1_revenue = quarterly_data[1]
    q2_revenue = quarterly_data[2]
    q3_revenue = quarterly_data[3]
    q4_revenue = quarterly_data[4]

    # Get monthly revenue for current year (for detailed breakdown)
    cursor.execute("""
        SELECT 
            MONTH(booking_time) as month,
            SUM(total_fare) as revenue
        FROM bookings
        WHERE YEAR(booking_time) = YEAR(CURRENT_DATE)
        GROUP BY MONTH(booking_time)
        ORDER BY month
    """)
    monthly_results = cursor.fetchall()
    
    # Initialize monthly revenue dict (1-12 for Jan-Dec)
    monthly_data = {m: 0 for m in range(1, 13)}
    for row in monthly_results:
        monthly_data[row['month']] = float(row['revenue']) if row['revenue'] else 0
    
    # Monthly data for each quarter
    q1_months = [monthly_data[1], monthly_data[2], monthly_data[3]]  # Jan, Feb, Mar
    q2_months = [monthly_data[4], monthly_data[5], monthly_data[6]]  # Apr, May, Jun
    q3_months = [monthly_data[7], monthly_data[8], monthly_data[9]]  # Jul, Aug, Sep
    q4_months = [monthly_data[10], monthly_data[11], monthly_data[12]]  # Oct, Nov, Dec

    # Get user count
    cursor.execute("SELECT COUNT(*) as user_count FROM users")
    user_count_row = cursor.fetchone()
    user_count = user_count_row['user_count']

    # Get mode stats
    cursor.execute("SELECT mode, COUNT(*) as count FROM bookings GROUP BY mode")
    mode_stats = cursor.fetchall()

    # Get holiday mode status
    cursor.execute("SELECT value FROM settings WHERE key_name = 'holiday_mode'")
    holiday_row = cursor.fetchone()
    holiday_mode = holiday_row['value'] == '1' if holiday_row else False

    # Get booking counts for each mode
    cursor.execute("SELECT COUNT(*) as bus_count FROM bookings WHERE mode = 'bus'")
    bus_count = cursor.fetchone()['bus_count']

    cursor.execute("SELECT COUNT(*) as train_count FROM bookings WHERE mode = 'train'")
    train_count = cursor.fetchone()['train_count']

    cursor.execute("SELECT COUNT(*) as flight_count FROM bookings WHERE mode = 'flight'")
    flight_count = cursor.fetchone()['flight_count']

    # Generate real ML-based data for fare analysis charts by mode
    import datetime
    from datetime import date, timedelta

    # Generate date labels for the last 7 days
    date_labels = []
    for i in range(7):
        date_labels.append((date.today() - timedelta(days=6-i)).strftime('%d %b'))

    # Base fares for each mode
    bus_base_fare = 500.0
    train_base_fare = 1200.0
    flight_base_fare = 3500.0

    total_seats = 50
    # Set travel date to 7 days in future for normal pricing (not last minute)
    travel_date_str = (date.today() + timedelta(days=7)).isoformat()

    # Generate fare data for each mode over 7 days
    bus_fares = []
    train_fares = []
    flight_fares = []

    for i in range(7):
        # Simulate varying available seats to represent different demand levels
        available = max(1, total_seats - (i % 10) * 5)  # Varies from 50 to 1

        # Vary travel conditions to show dynamic pricing: festival, weekend, or normal
        if i % 7 == 0:
            date_str = 'festival'  # High fares during festival periods
        elif i % 3 == 0:
            date_str = 'weekend'  # Moderate increase on weekends
        else:
            date_str = travel_date_str  # Normal weekday pricing

        # Use ML prediction for dynamic fares for each mode
        bus_fares.append(predict_fare(bus_base_fare, total_seats, available, date_str))
        train_fares.append(predict_fare(train_base_fare, total_seats, available, date_str))
        flight_fares.append(predict_fare(flight_base_fare, total_seats, available, date_str))

    cursor.close()
    conn.close()
    return render_template("admin/admin_dashboard.html", bookings=bookings, total_revenue=total_revenue, q1_revenue=q1_revenue, q2_revenue=q2_revenue, q3_revenue=q3_revenue, q4_revenue=q4_revenue, q1_months=q1_months, q2_months=q2_months, q3_months=q3_months, q4_months=q4_months, user_count=user_count, mode_stats=mode_stats, date_labels=date_labels, bus_fares=bus_fares, train_fares=train_fares, flight_fares=flight_fares, bus_base_fare=bus_base_fare, train_base_fare=train_base_fare, flight_base_fare=flight_base_fare, bus_count=bus_count, train_count=train_count, flight_count=flight_count, holiday_mode=holiday_mode, time_labels=date_labels, dynamic_fares=bus_fares, base_fares=[bus_base_fare] * len(date_labels))

# ... rest of the file remains unchanged
