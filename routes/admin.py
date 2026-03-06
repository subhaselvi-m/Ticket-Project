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

@admin_bp.route("/admin/charts")
@admin_required
def admin_charts():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get fare analytics by mode
    cursor.execute("""
        SELECT mode, COUNT(*) as booking_count, AVG(fare) as avg_fare, SUM(total_fare) as total_revenue
        FROM bookings
        GROUP BY mode
    """)
    fare_analytics = cursor.fetchall()

    # Get daily bookings for the last 30 days
    cursor.execute("""
        SELECT DATE(booking_time) as date, COUNT(*) as bookings
        FROM bookings
        WHERE booking_time >= DATE_SUB(NOW(), INTERVAL 30 DAY)
        GROUP BY DATE(booking_time)
        ORDER BY date
    """)
    daily_bookings = cursor.fetchall()

    # Get all fares for chart
    cursor.execute("SELECT fare FROM bookings")
    fare_rows = cursor.fetchall()
    fares = [row['fare'] for row in fare_rows] if fare_rows else []

    cursor.close()
    conn.close()

    # Festival price increase data
    base_fare = 1000  # Example base fare
    total_seats = 50
    booked_seats = 30  # Medium demand

    festival_data = []
    weekend_data = []
    mode_configs = [
        {'name': 'Bus', 'base_multiplier': 1.0},
        {'name': 'Train', 'base_multiplier': 1.2},
        {'name': 'Flight', 'base_multiplier': 2.5}
    ]

    for mode_config in mode_configs:
        mode_base_fare = base_fare * mode_config['base_multiplier']
        normal_fare = float(predict_fare(mode_base_fare, total_seats, booked_seats, None))
        festival_fare = float(predict_fare(mode_base_fare, total_seats, booked_seats, 'festival'))
        weekend_fare = normal_fare * 1.3  # Fixed 30% increase for weekend chart
        increase_percentage = round(((festival_fare - normal_fare) / normal_fare) * 100, 1)
        weekend_increase_percentage = round(((weekend_fare - normal_fare) / normal_fare) * 100, 1)
        festival_data.append({
            'mode': mode_config['name'],
            'normal_fare': round(normal_fare, 2),
            'festival_fare': round(festival_fare, 2),
            'increase_percentage': increase_percentage
        })
        weekend_data.append({
            'mode': mode_config['name'],
            'normal_fare': round(normal_fare, 2),
            'weekend_fare': round(weekend_fare, 2),
            'increase_percentage': weekend_increase_percentage
        })

    return render_template("admin/admin_charts.html", fare_analytics=fare_analytics, daily_bookings=daily_bookings, fares=fares, festival_data=festival_data, weekend_data=weekend_data)

@admin_bp.route("/admin/price-simulation", methods=["GET", "POST"])
@admin_required
def price_simulation():
    user_discount = 0
    user_name = None
    user_bookings = 0
    overall_stats = {}

    # Fetch overall statistics
    conn = get_db_connection()
    cursor = conn.cursor()

    # Total bookings
    cursor.execute("SELECT COUNT(*) as total_bookings FROM bookings")
    overall_stats['total_bookings'] = cursor.fetchone()['total_bookings']

    # Total revenue
    cursor.execute("SELECT SUM(total_fare) as total_revenue FROM bookings")
    revenue_row = cursor.fetchone()
    overall_stats['total_revenue'] = revenue_row['total_revenue'] if revenue_row['total_revenue'] else 0

    # Average fare
    cursor.execute("SELECT AVG(fare) as avg_fare FROM bookings")
    avg_row = cursor.fetchone()
    overall_stats['avg_fare'] = round(avg_row['avg_fare'], 2) if avg_row['avg_fare'] else 0

    # Bookings by mode
    cursor.execute("SELECT mode, COUNT(*) as count FROM bookings GROUP BY mode")
    overall_stats['mode_stats'] = cursor.fetchall()

    # Top users by bookings
    cursor.execute("""
        SELECT u.name, COUNT(b.id) as booking_count
        FROM users u
        LEFT JOIN bookings b ON u.id = b.user_id
        GROUP BY u.id, u.name
        ORDER BY booking_count DESC
        LIMIT 5
    """)
    overall_stats['top_users'] = cursor.fetchall()

    # Additional overall statistics
    # Revenue by mode
    cursor.execute("SELECT mode, SUM(total_fare) as revenue FROM bookings GROUP BY mode")
    overall_stats['revenue_by_mode'] = cursor.fetchall()

    # Daily bookings trend (last 7 days)
    cursor.execute("""
        SELECT DATE(booking_time) as date, COUNT(*) as bookings
        FROM bookings
        WHERE booking_time >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        GROUP BY DATE(booking_time)
        ORDER BY date DESC
    """)
    overall_stats['daily_bookings'] = cursor.fetchall()

    # User engagement stats
    cursor.execute("SELECT COUNT(*) as total_users FROM users")
    overall_stats['total_users'] = cursor.fetchone()['total_users']

    cursor.execute("SELECT COUNT(*) as active_users FROM users WHERE id IN (SELECT DISTINCT user_id FROM bookings)")
    overall_stats['active_users'] = cursor.fetchone()['active_users']

    # Rating distribution
    cursor.execute("SELECT rating, COUNT(*) as count FROM reviews GROUP BY rating ORDER BY rating")
    rating_distribution = cursor.fetchall()
    overall_stats['rating_distribution'] = rating_distribution

    # Average bookings per user
    if overall_stats['active_users'] > 0:
        overall_stats['avg_bookings_per_user'] = round(overall_stats['total_bookings'] / overall_stats['active_users'], 2)
    else:
        overall_stats['avg_bookings_per_user'] = 0

    # Hourly booking analysis (all 24 hours)
    cursor.execute("""
        SELECT HOUR(booking_time) as hour, COUNT(*) as bookings
        FROM bookings
        GROUP BY HOUR(booking_time)
        ORDER BY hour
    """)
    hourly_bookings = cursor.fetchall()
    overall_stats['hourly_bookings'] = hourly_bookings

    # Peak booking hour (for backward compatibility)
    if hourly_bookings:
        peak_hour_row = max(hourly_bookings, key=lambda x: x['bookings'])
    else:
        peak_hour_row = {'hour': 0, 'bookings': 0}

    if request.method == "POST":
        user_input = request.form.get("user_input", "").strip()
        if user_input:
            # Special case for Jesi demo
            if user_input.lower() == "jesi":
                user_name = "Jesi"
                user_bookings = 8
                user_discount = 100  # Based on 8 bookings (>=5)
                modes_booked = ["bus", "train"]  # Example
                user_booking_history = []  # Not needed for demo
            else:
                conn2 = get_db_connection()
                cursor2 = conn2.cursor()
                # Try to find user by ID or name
                cursor2.execute("SELECT id, name FROM users WHERE id = %s OR name LIKE %s", (user_input, f"%{user_input}%"))
                user = cursor2.fetchone()
                if user:
                    user_name = user['name']
                    # Get booking count for discount calculation
                    cursor2.execute("SELECT COUNT(*) as booking_count FROM bookings WHERE user_id = %s", (user['id'],))
                    booking_row = cursor2.fetchone()
                    user_bookings = booking_row['booking_count'] if booking_row else 0

                    # Calculate discount based on booking history - fixed amount discount for high fares
                    if user_bookings >= 10:
                        user_discount = 150  # ₹150 discount for loyal users
                    elif user_bookings >= 5:
                        user_discount = 100  # ₹100 discount
                    elif user_bookings >= 2:
                        user_discount = 50   # ₹50 discount

                    # Get distinct modes booked by the user
                    cursor2.execute("SELECT DISTINCT mode FROM bookings WHERE user_id = %s", (user['id'],))
                    modes_booked = [row['mode'] for row in cursor2.fetchall()]

                    # Get user booking history for timeline chart
                    cursor2.execute("""
                        SELECT DATE(booking_time) as date, COUNT(*) as bookings
                        FROM bookings
                        WHERE user_id = %s AND booking_time >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                        GROUP BY DATE(booking_time)
                        ORDER BY date
                    """, (user['id'],))
                    user_booking_history = cursor2.fetchall()
                else:
                    flash("User not found. Please enter a valid user ID or name.", "warning")
                    modes_booked = []
                    user_booking_history = []
                cursor2.close()
                conn2.close()
        else:
            modes_booked = []
            user_booking_history = []

    # Simulate fares for different transport modes
    base_fare = 1000  # Example base fare
    total_seats = 50
    days_left = 7  # Fixed for simulation

    modes = []
    personalized_modes = []

    # Different transport modes with their base pricing
    mode_configs = [
        {'name': 'Bus', 'base_multiplier': 1.0},
        {'name': 'Train', 'base_multiplier': 1.2},
        {'name': 'Flight', 'base_multiplier': 2.5}
    ]

    for mode_config in mode_configs:
        mode_base_fare = base_fare * mode_config['base_multiplier']

        # Normal day fare
        normal_fare = float(predict_fare(mode_base_fare, total_seats, total_seats - 20, None))  # Medium demand
        modes.append({
            'mode': mode_config['name'],
            'type': 'Normal Day',
            'fare': normal_fare
        })
        if user_name:
            personalized_modes.append({
                'mode': mode_config['name'],
                'type': 'Normal Day',
                'fare': max(0, float(normal_fare - user_discount))  # Fixed amount discount
            })

        # Weekend fare
        weekend_fare = float(predict_fare(mode_base_fare, total_seats, total_seats - 20, 'weekend'))
        modes.append({
            'mode': mode_config['name'],
            'type': 'Weekend',
            'fare': weekend_fare
        })
        if user_name:
            personalized_modes.append({
                'mode': mode_config['name'],
                'type': 'Weekend',
                'fare': max(0, float(weekend_fare - user_discount))  # Fixed amount discount
            })

        # Festival fare
        festival_fare = float(predict_fare(mode_base_fare, total_seats, total_seats - 20, 'festival'))
        modes.append({
            'mode': mode_config['name'],
            'type': 'Festival',
            'fare': festival_fare
        })
        if user_name:
            personalized_modes.append({
                'mode': mode_config['name'],
                'type': 'Festival',
                'fare': max(0, float(festival_fare - user_discount))  # Fixed amount discount
            })

    # Prepare booked_scenarios for the template
    booked_scenarios = []
    if user_name and 'modes_booked' in locals():
        for i in range(len(modes)):
            if modes[i]['mode'] in modes_booked:
                booked_scenarios.append(modes[i])

    cursor.close()
    conn.close()

    return render_template("admin/price_simulation.html", scenarios=modes, personalizedData=personalized_modes if user_name else [], user_name=user_name, user_bookings=user_bookings, user_discount=user_discount, modes_booked=modes_booked if 'modes_booked' in locals() else [], overall_stats=overall_stats, booked_scenarios=booked_scenarios, user_booking_history=user_booking_history if 'user_booking_history' in locals() else [])

# Vehicle Management Routes

@admin_bp.route("/admin/buses")
@admin_required
def manage_buses():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM buses ORDER BY id DESC")
    buses = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("admin/manage_buses.html", vehicles=buses, vehicle_type="bus")

@admin_bp.route("/admin/trains")
@admin_required
def manage_trains():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.*, COALESCE(AVG(b.fare), t.payable_amount) as payable_amount
        FROM trains t
        LEFT JOIN bookings b ON t.id = b.vehicle_id AND b.mode = 'train'
        GROUP BY t.id
        ORDER BY t.id DESC
    """)
    trains = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("admin/manage_trains.html", vehicles=trains, vehicle_type="train")

@admin_bp.route("/admin/flights")
@admin_required
def manage_flights():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM flights ORDER BY id DESC")
    flights = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("admin/manage_flights.html", vehicles=flights, vehicle_type="flight")

@admin_bp.route("/admin/toggle-holiday-mode", methods=["POST"])
@admin_required
def toggle_holiday_mode():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check current holiday mode status
    cursor.execute("SELECT value FROM settings WHERE key_name = 'holiday_mode'")
    current_row = cursor.fetchone()

    if current_row:
        # Toggle the value
        new_value = '0' if current_row['value'] == '1' else '1'
        cursor.execute("UPDATE settings SET value = %s WHERE key_name = 'holiday_mode'", (new_value,))
    else:
        # Insert new setting
        cursor.execute("INSERT INTO settings (key_name, value) VALUES ('holiday_mode', '1')")

    conn.commit()
    cursor.close()
    conn.close()

    flash("Holiday mode toggled successfully", "success")
    return redirect(url_for("admin.admin_dashboard"))

@admin_bp.route("/admin/<vehicle_type>/add", methods=["GET", "POST"])
@admin_required
def add_vehicle(vehicle_type):
    if vehicle_type not in ['bus', 'train', 'flight']:
        flash("Invalid vehicle type", "danger")
        return redirect(url_for("admin.admin_dashboard"))

    if request.method == "POST":
        name = request.form["name"]
        source = request.form["source"]
        destination = request.form["destination"]
        departure_time = request.form["departure_time"]
        arrival_time = request.form["arrival_time"]
        base_fare = request.form["base_fare"]
        seats_total = request.form["seats_total"]
        seats_available = request.form["seats_available"]
        service = request.form["service"]
        number = request.form["number"]

        conn = get_db_connection()
        cursor = conn.cursor()

        if vehicle_type == "bus":
            payable_amount = request.form["payable_amount"]
            cursor.execute("""
                INSERT INTO buses (name, source, destination, departure_time, arrival_time, base_fare, payable_amount, seats_total, seats_available, service, number)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (name, source, destination, departure_time, arrival_time, base_fare, payable_amount, seats_total, seats_available, service, number))
        elif vehicle_type == "train":
            payable_amount = request.form["payable_amount"]
            quota = request.form["quota"]
            cursor.execute("""
                INSERT INTO trains (name, source, destination, departure_time, arrival_time, base_fare, payable_amount, seats_total, seats_available, service, number, quota)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (name, source, destination, departure_time, arrival_time, base_fare, payable_amount, seats_total, seats_available, service, number, quota))
        elif vehicle_type == "flight":
            vehicle_class = request.form["class"]
            cursor.execute("""
                INSERT INTO flights (name, source, destination, departure_time, arrival_time, base_fare, seats_total, seats_available, service, number, class)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (name, source, destination, departure_time, arrival_time, base_fare, seats_total, seats_available, service, number, vehicle_class))

        conn.commit()
        cursor.close()
        conn.close()
        flash(f"{vehicle_type.capitalize()} added successfully", "success")
        # Handle pluralization correctly
        manage_endpoint = "admin.manage_buses" if vehicle_type == "bus" else f"admin.manage_{vehicle_type}s"
        return redirect(url_for(manage_endpoint))

    return render_template("admin/add_edit_vehicle.html", vehicle_type=vehicle_type, action="add", vehicle=None)

@admin_bp.route("/admin/bus/add", methods=["GET", "POST"])
@admin_required
def bus_add():
    return add_vehicle("bus")

@admin_bp.route("/admin/<vehicle_type>/edit/<int:vehicle_id>", methods=["GET", "POST"])
@admin_required
def edit_vehicle(vehicle_type, vehicle_id):
    if vehicle_type not in ['bus', 'train', 'flight']:
        flash("Invalid vehicle type", "danger")
        return redirect(url_for("admin.admin_dashboard"))

    conn = get_db_connection()
    cursor = conn.cursor()

    table = "buses" if vehicle_type == "bus" else f"{vehicle_type}s"
    cursor.execute(f"SELECT * FROM {table} WHERE id = %s", (vehicle_id,))
    vehicle = cursor.fetchone()

    if not vehicle:
        cursor.close()
        conn.close()
        flash("Vehicle not found", "danger")
        # Handle pluralization correctly
        manage_endpoint = "admin.manage_buses" if vehicle_type == "bus" else f"admin.manage_{vehicle_type}s"
        return redirect(url_for(manage_endpoint))

    if request.method == "POST":
        name = request.form["name"]
        source = request.form["source"]
        destination = request.form["destination"]
        departure_time = request.form["departure_time"]
        arrival_time = request.form["arrival_time"]
        base_fare = request.form["base_fare"]
        seats_total = request.form["seats_total"]
        seats_available = request.form["seats_available"]
        service = request.form["service"]
        number = request.form["number"]

        if vehicle_type == "bus":
            payable_amount = request.form["payable_amount"]
            cursor.execute("""
                UPDATE buses SET name=%s, source=%s, destination=%s, departure_time=%s, arrival_time=%s,
                base_fare=%s, payable_amount=%s, seats_total=%s, seats_available=%s, service=%s, number=%s WHERE id=%s
            """, (name, source, destination, departure_time, arrival_time, base_fare, payable_amount, seats_total, seats_available, service, number, vehicle_id))
        elif vehicle_type == "train":
            payable_amount = request.form["payable_amount"]
            quota = request.form["quota"]
            cursor.execute("""
                UPDATE trains SET name=%s, source=%s, destination=%s, departure_time=%s, arrival_time=%s,
                base_fare=%s, payable_amount=%s, seats_total=%s, seats_available=%s, service=%s, number=%s, quota=%s WHERE id=%s
            """, (name, source, destination, departure_time, arrival_time, base_fare, payable_amount, seats_total, seats_available, service, number, quota, vehicle_id))
        elif vehicle_type == "flight":
            payable_amount = request.form["payable_amount"]
            vehicle_class = request.form["class"]
            cursor.execute("""
                UPDATE flights SET name=%s, source=%s, destination=%s, departure_time=%s, arrival_time=%s,
                base_fare=%s, payable_amount=%s, seats_total=%s, seats_available=%s, service=%s, number=%s, class=%s WHERE id=%s
            """, (name, source, destination, departure_time, arrival_time, base_fare, payable_amount, seats_total, seats_available, service, number, vehicle_class, vehicle_id))

        conn.commit()
        cursor.close()
        conn.close()
        flash(f"{vehicle_type.capitalize()} updated successfully", "success")
        # Handle pluralization correctly
        manage_endpoint = "admin.manage_buses" if vehicle_type == "bus" else f"admin.manage_{vehicle_type}s"
        return redirect(url_for(manage_endpoint))

    cursor.close()
    conn.close()
    return render_template("admin/add_edit_vehicle.html", vehicle_type=vehicle_type, action="edit", vehicle=vehicle)

@admin_bp.route("/admin/<vehicle_type>/delete/<int:vehicle_id>", methods=["POST"])
@admin_required
def delete_vehicle(vehicle_type, vehicle_id):
    if vehicle_type not in ['bus', 'train', 'flight']:
        flash("Invalid vehicle type", "danger")
        return redirect(url_for("admin.admin_dashboard"))

    conn = get_db_connection()
    cursor = conn.cursor()

    table = "buses" if vehicle_type == "bus" else f"{vehicle_type}s"
    cursor.execute(f"DELETE FROM {table} WHERE id = %s", (vehicle_id,))
    conn.commit()
    cursor.close()
    conn.close()

    flash(f"{vehicle_type.capitalize()} deleted successfully", "success")
    # Handle pluralization correctly
    manage_endpoint = "admin.manage_buses" if vehicle_type == "bus" else f"admin.manage_{vehicle_type}s"
    return redirect(url_for(manage_endpoint))

@admin_bp.route("/admin/all-bookings")
@admin_required
def all_bookings():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings ORDER BY booking_time DESC")
    bookings = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("admin/all_bookings.html", bookings=bookings)

@admin_bp.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin.admin_login"))
