from flask import Blueprint, render_template, request, redirect, session, flash, url_for, send_file
from db.db import get_db_connection
from utils import login_required, predict_fare
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
import random
import json

tickets_bp = Blueprint('tickets', __name__)

@tickets_bp.route("/download-certificate/<int:bid>")
@login_required
def generate_certificate(bid):
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1️⃣ Get booking row (base info)
    cursor.execute("""
        SELECT * FROM bookings
        WHERE id = %s AND user_id = %s
    """, (bid, session["user_id"]))
    base_booking = cursor.fetchone()

    if not base_booking:
        cursor.close()
        conn.close()
        return "Certificate not found", 404

    # 2️⃣ Get ALL passengers of this booking (same time + vehicle)
    cursor.execute("""
        SELECT * FROM bookings
        WHERE user_id=%s AND vehicle_id=%s AND booking_time=%s
    """, (
        base_booking["user_id"],
        base_booking["vehicle_id"],
        base_booking["booking_time"]
    ))
    all_rows = cursor.fetchall()

    # 3️⃣ Vehicle details
    mode = base_booking["mode"]
    table = "buses" if mode == "bus" else "trains" if mode == "train" else "flights"
    cursor.execute(f"SELECT * FROM {table} WHERE id=%s", (base_booking["vehicle_id"],))
    v = cursor.fetchone()

    # 4️⃣ User details
    cursor.execute("SELECT name, phone FROM users WHERE id=%s", (base_booking["user_id"],))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    # ---- PREPARE DATA ----
    passenger_names = ", ".join([str(r.get("passenger_name", "N/A")) for r in all_rows])
    seat_numbers = ", ".join([str(r.get("seat", "N/A")) for r in all_rows])
    total_fare = sum([r.get("fare", 0) for r in all_rows])
    travel_date = session.get("travel_date", "N/A")
    departure_time = v.get("departure_time", "N/A")
    arrival_time = v.get("arrival_time", "N/A")
    service = v.get("service", "N/A")
    number = v.get("number", "N/A")
    passenger_count = len(all_rows)
    if mode == "train":
        quota = v.get("quota", "General")
        pnr = "".join(random.choices("0123456789", k=10))
    elif mode == "flight":
        flight_class = v.get("class", "Economy")

    # ---- PDF CERTIFICATE ----
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)

    # HEADER
    p.setFillColor(colors.HexColor("#2c3e50"))
    p.rect(50, 700, 512, 80, fill=True, stroke=False)
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 16)
    p.drawString(70, 745, "CERTIFICATE OF BOOKING")
    p.drawCentredString(306, 720, f"Booking ID: {bid}")

    # BODY
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 14)
    p.drawCentredString(306, 665, v["name"].upper())

    p.setFont("Helvetica", 11)
    p.drawString(70, 640, f"Date: {travel_date}")
    p.drawString(70, 615, f"Departure Time: {departure_time}")
    p.drawString(300, 615, f"Arrival Time: {arrival_time}")
    p.drawString(70, 590, f"Service: {service}")
    p.drawString(300, 590, f"Number: {number}")
    p.drawString(70, 565, f"Passenger Count: {passenger_count}")
    p.drawString(300, 565, f"Certificate No: {bid}")

    y_pos = 540
    if mode == "train":
        p.drawString(70, y_pos, f"PNR: {pnr}")
        p.drawString(300, y_pos, f"Quota: {quota}")
        y_pos -= 25
    elif mode == "flight":
        p.drawString(70, y_pos, f"Class: {flight_class}")
        y_pos -= 25

    p.drawString(70, y_pos, f"Passenger(s): {passenger_names}")
    y_pos -= 25
    p.drawString(70, y_pos, f"Seat(s): {seat_numbers}")
    y_pos -= 25
    if mode == "bus":
        p.drawString(70, y_pos, f"Pickup: {base_booking.get('pickup_point', 'N/A')}")
        y_pos -= 25
        p.drawString(70, y_pos, f"Drop: {base_booking.get('drop_point', 'N/A')}")
        y_pos -= 25
    p.drawString(70, y_pos, f"Contact: {user['phone']}")
    y_pos -= 25

    p.setFont("Helvetica-Bold", 12)
    p.drawRightString(542, y_pos, f"Total Fare: ₹{total_fare}")

    # FOOTER
    footer_y = y_pos - 50
    p.setFillColor(colors.HexColor("#d84e55"))
    p.rect(50, footer_y, 512, 30, fill=True, stroke=False)
    p.setFillColor(colors.white)
    p.drawCentredString(306, footer_y + 10, "VALID BOOKING CERTIFICATE")

    p.setFont("Helvetica", 10)
    p.setFillColor(colors.black)
    p.drawCentredString(306, footer_y - 20, "Thank you for choosing our service! Have a safe journey.")

    p.showPage()
    p.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"{mode}_certificate_{bid}.pdf",
        mimetype="application/pdf"
    )

@tickets_bp.route("/download-ticket/<int:bid>")
@login_required
def generate_pdf(bid):
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1️⃣ Get booking row (base info)
    cursor.execute("""
        SELECT * FROM bookings
        WHERE id = %s AND user_id = %s
    """, (bid, session["user_id"]))
    base_booking = cursor.fetchone()

    if not base_booking:
        cursor.close()
        conn.close()
        return "Ticket not found", 404

    # 2️⃣ Get ALL passengers of this booking (same time + vehicle)
    cursor.execute("""
        SELECT * FROM bookings
        WHERE user_id=%s AND vehicle_id=%s AND booking_time=%s
    """, (
        base_booking["user_id"],
        base_booking["vehicle_id"],
        base_booking["booking_time"]
    ))
    all_rows = cursor.fetchall()

    # 3️⃣ Vehicle details
    mode = base_booking["mode"]
    table = "buses" if mode == "bus" else "trains" if mode == "train" else "flights"
    cursor.execute(f"SELECT * FROM {table} WHERE id=%s", (base_booking["vehicle_id"],))
    v = cursor.fetchone()

    # 4️⃣ User details
    cursor.execute("SELECT name, phone FROM users WHERE id=%s", (base_booking["user_id"],))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    # ---- PREPARE DATA ----
    passenger_names = ", ".join([str(r.get("passenger_name", "N/A")) for r in all_rows])
    seat_numbers = ", ".join([str(r.get("seat", "N/A")) for r in all_rows])
    total_fare = sum([r.get("fare", 0) for r in all_rows])
    travel_date = session.get("travel_date", "N/A")
    departure_time = v.get("departure_time", "N/A")
    arrival_time = v.get("arrival_time", "N/A")
    service = v.get("service", "N/A")
    number = v.get("number", "N/A")
    passenger_count = len(all_rows)
    if mode == "train":
        quota = v.get("quota", "General")
        pnr = "".join(random.choices("0123456789", k=10))
    elif mode == "flight":
        flight_class = v.get("class", "Economy")

    # ---- PDF ----
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)

    # HEADER
    p.setFillColor(colors.HexColor("#2c3e50"))
    p.rect(50, 700, 512, 80, fill=True, stroke=False)
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 16)
    p.drawString(70, 745, v["source"])
    p.drawString(400, 745, v["destination"])
    p.drawString(270, 745, "➔")

    # BODY
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 14)
    p.drawCentredString(306, 665, v["name"].upper())

    p.setFont("Helvetica", 11)
    p.drawString(70, 640, f"Date: {travel_date}")
    p.drawString(70, 615, f"Departure Time: {departure_time}")
    p.drawString(300, 615, f"Arrival Time: {arrival_time}")
    p.drawString(70, 590, f"Service: {service}")
    p.drawString(300, 590, f"Number: {number}")
    p.drawString(70, 565, f"Passenger Count: {passenger_count}")
    p.drawString(300, 565, f"Ticket No: {bid}")

    y_pos = 540
    if mode == "train":
        p.drawString(70, y_pos, f"PNR: {pnr}")
        p.drawString(300, y_pos, f"Quota: {quota}")
        y_pos -= 25
    elif mode == "flight":
        p.drawString(70, y_pos, f"Class: {flight_class}")
        y_pos -= 25

    p.drawString(70, y_pos, f"Passenger(s): {passenger_names}")
    y_pos -= 25
    p.drawString(70, y_pos, f"Seat(s): {seat_numbers}")
    y_pos -= 25
    if mode == "bus":
        p.drawString(70, y_pos, f"Pickup: {base_booking.get('pickup_point', 'N/A')}")
        y_pos -= 25
        p.drawString(70, y_pos, f"Drop: {base_booking.get('drop_point', 'N/A')}")
        y_pos -= 25
    p.drawString(70, y_pos, f"Contact: {user['phone']}")
    y_pos -= 25

    p.setFont("Helvetica-Bold", 12)
    p.drawRightString(542, y_pos, f"Total Fare: ₹{total_fare}")

    # FOOTER
    footer_y = y_pos - 50
    p.setFillColor(colors.HexColor("#d84e55"))
    p.rect(50, footer_y, 512, 30, fill=True, stroke=False)
    p.setFillColor(colors.white)
    p.drawCentredString(306, footer_y + 10, "VALID DIGITAL TICKET")

    p.setFont("Helvetica", 10)
    p.setFillColor(colors.black)
    p.drawCentredString(306, footer_y - 20, "Thank you for choosing our service!")

    p.showPage()
    p.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"{mode}_ticket_{bid}.pdf",
        mimetype="application/pdf"
    )

@tickets_bp.route("/track-journey/<int:bid>")
@login_required
def track_journey(bid):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get booking details
    cursor.execute("""
        SELECT * FROM bookings
        WHERE id = %s AND user_id = %s
    """, (bid, session["user_id"]))
    booking = cursor.fetchone()

    if not booking:
        cursor.close()
        conn.close()
        return "Booking not found", 404

    cursor.close()
    conn.close()

    # Redirect to existing track_location route
    return redirect(url_for('tickets.track_location', mode=booking['mode'], vehicle_id=booking['vehicle_id']))

@tickets_bp.route("/bookings")
@login_required
def booking_history():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get search and filter parameters
    search_query = request.args.get('search', '').strip()
    date_filter = request.args.get('date', '').strip()
    status_filter = request.args.get('status', 'all').strip()

    # Build the base query
    query = """
        SELECT id, vehicle_id, mode, GROUP_CONCAT(passenger_name) as passengers,
               booking_time, total_fare, pickup_point, drop_point, status
        FROM bookings
        WHERE user_id = %s
    """
    params = [session["user_id"]]

    # Add status filter
    if status_filter == 'active':
        query += " AND status = 'active'"
    elif status_filter == 'cancelled':
        query += " AND status = 'cancelled'"
    # If 'all', don't add any status filter (show all)

    # Add search filter (search by passenger name or booking ID)
    if search_query:
        query += " AND (passenger_name LIKE %s OR id LIKE %s)"
        search_pattern = f"%{search_query}%"
        params.extend([search_pattern, search_pattern])

    # Add date filter
    if date_filter:
        query += " AND DATE(booking_time) = %s"
        params.append(date_filter)

    # Group and order
    query += " GROUP BY booking_time ORDER BY booking_time DESC"

    cursor.execute(query, params)
    history = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template("booking/booking_history.html", 
                         history=history, 
                         search_query=search_query,
                         date_filter=date_filter,
                         status_filter=status_filter)

@tickets_bp.route("/cancel-ticket/<int:bid>", methods=["GET", "POST"])
@login_required
def cancel_ticket(bid):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get booking details
    cursor.execute("""
        SELECT * FROM bookings
        WHERE id = %s AND user_id = %s AND status = 'active'
    """, (bid, session["user_id"]))
    booking = cursor.fetchone()

    if not booking:
        cursor.close()
        conn.close()
        flash("Booking not found or already cancelled.", "danger")
        return redirect(url_for("tickets.booking_history"))

    # Get all related bookings (same booking_time and vehicle)
    cursor.execute("""
        SELECT * FROM bookings
        WHERE user_id = %s AND vehicle_id = %s AND booking_time = %s AND status = 'active'
    """, (session["user_id"], booking["vehicle_id"], booking["booking_time"]))
    related_bookings = cursor.fetchall()

    if request.method == "POST":
        try:
            # Update booking status to cancelled
            cursor.execute("""
                UPDATE bookings SET status = 'cancelled'
                WHERE user_id = %s AND vehicle_id = %s AND booking_time = %s
            """, (session["user_id"], booking["vehicle_id"], booking["booking_time"]))

            # Update seats_available in vehicle table
            table = "buses" if booking["mode"] == "bus" else "trains" if booking["mode"] == "train" else "flights"
            cursor.execute(f"""
                UPDATE {table} SET seats_available = seats_available + %s
                WHERE id = %s
            """, (len(related_bookings), booking["vehicle_id"]))

            conn.commit()
            flash("Ticket cancelled successfully. Refund will be processed.", "success")
            cursor.close()
            conn.close()
            return redirect(url_for("tickets.refund_success", bid=bid))
        except Exception as e:
            conn.rollback()
            flash(f"Error cancelling ticket: {str(e)}", "danger")
            cursor.close()
            conn.close()
            return redirect(url_for("tickets.booking_history"))

    cursor.close()
    conn.close()

    # Get vehicle details for display
    conn = get_db_connection()
    cursor = conn.cursor()
    table = "buses" if booking["mode"] == "bus" else "trains" if booking["mode"] == "train" else "flights"
    cursor.execute(f"SELECT * FROM {table} WHERE id = %s", (booking["vehicle_id"],))
    vehicle = cursor.fetchone()
    cursor.close()
    conn.close()

    return render_template("booking/cancel_ticket.html", booking=booking, vehicle=vehicle, related_bookings=related_bookings)

@tickets_bp.route("/refund-success/<int:bid>")
@login_required
def refund_success(bid):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get cancelled booking details
    cursor.execute("""
        SELECT * FROM bookings
        WHERE id = %s AND user_id = %s AND status = 'cancelled'
    """, (bid, session["user_id"]))
    booking = cursor.fetchone()

    if not booking:
        cursor.close()
        conn.close()
        flash("Refund details not found.", "danger")
        return redirect(url_for("tickets.booking_history"))

    # Get all related cancelled bookings
    cursor.execute("""
        SELECT * FROM bookings
        WHERE user_id = %s AND vehicle_id = %s AND booking_time = %s AND status = 'cancelled'
    """, (session["user_id"], booking["vehicle_id"], booking["booking_time"]))
    related_bookings = cursor.fetchall()

    cursor.close()
    conn.close()

    total_refund = sum([b["fare"] for b in related_bookings])
    return render_template("booking/refund_success.html", booking=booking, related_bookings=related_bookings, total_refund=total_refund)

@tickets_bp.route("/track-location/<mode>/<int:vehicle_id>")
@login_required
def track_location(mode, vehicle_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    table = "buses" if mode == "bus" else "trains" if mode == "train" else "flights"
    cursor.execute(f"SELECT * FROM {table} WHERE id = %s", (vehicle_id,))
    vehicle = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template("trip/track_location.html", vehicle=vehicle, mode=mode)

@tickets_bp.route("/fare-chart")
@login_required
def fare_chart():
    return render_template("fare_chart.html")

@tickets_bp.route("/fare-comparison")
@login_required
def fare_comparison():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get user's booking history with fare comparisons
    cursor.execute("""
        SELECT
            b.id as booking_id,
            b.mode,
            b.fare as booked_fare,
            b.total_fare,
            b.booking_time,
            b.passenger_name,
            CASE
                WHEN b.mode = 'bus' THEN bus.name
                WHEN b.mode = 'train' THEN train.name
                WHEN b.mode = 'flight' THEN flight.name
            END as vehicle_name,
            CASE
                WHEN b.mode = 'bus' THEN bus.source
                WHEN b.mode = 'train' THEN train.source
                WHEN b.mode = 'flight' THEN flight.source
            END as source,
            CASE
                WHEN b.mode = 'bus' THEN bus.destination
                WHEN b.mode = 'train' THEN train.destination
                WHEN b.mode = 'flight' THEN flight.destination
            END as destination,
            CASE
                WHEN b.mode = 'bus' THEN bus.departure_time
                WHEN b.mode = 'train' THEN train.departure_time
                WHEN b.mode = 'flight' THEN flight.departure_time
            END as departure_time,
            CASE
                WHEN b.mode = 'bus' THEN bus.base_fare
                WHEN b.mode = 'train' THEN train.base_fare
                WHEN b.mode = 'flight' THEN flight.base_fare
            END as base_fare
        FROM bookings b
        LEFT JOIN buses bus ON b.mode = 'bus' AND b.vehicle_id = bus.id
        LEFT JOIN trains train ON b.mode = 'train' AND b.vehicle_id = train.id
        LEFT JOIN flights flight ON b.mode = 'flight' AND b.vehicle_id = flight.id
        WHERE b.user_id = %s AND b.status = 'active'
        ORDER BY b.booking_time DESC
    """, (session["user_id"],))

    bookings = cursor.fetchall()

    # Calculate fare comparisons
    fare_comparisons = []
    total_savings = 0
    total_difference = 0
    total_base_fare = 0
    total_paid_amount = 0

    for booking in bookings:
        # Handle None values for base_fare
        base_fare = booking['base_fare'] if booking['base_fare'] is not None else booking['booked_fare']

        # Simulate current fare (could be different from booked fare due to dynamic pricing)
        # For demo purposes, we'll assume current fare is base_fare +/- some variation
        import random
        variation = random.uniform(-0.1, 0.3)  # -10% to +30% variation
        current_fare = float(base_fare) * (1 + variation)

        # Calculate savings (if current fare is higher than booked fare)
        booked_fare_float = float(booking['booked_fare'])
        savings = max(0, current_fare - booked_fare_float)
        price_difference = current_fare - booked_fare_float

        comparison = {
            'booking_id': booking['booking_id'],
            'mode': booking['mode'],
            'vehicle_name': booking['vehicle_name'] or f"{booking['mode'].title()} Service",
            'source': booking['source'],
            'destination': booking['destination'],
            'departure_time': booking['departure_time'],
            'base_fare': round(base_fare, 2),
            'booked_fare': round(booking['booked_fare'], 2),
            'current_fare': round(current_fare, 2),
            'price_difference': round(price_difference, 2),
            'savings': round(savings, 2),
            'booking_time': booking['booking_time']
        }

        fare_comparisons.append(comparison)
        total_savings += savings
        total_difference += price_difference
        total_base_fare += float(base_fare)
        total_paid_amount += booked_fare_float

    cursor.close()
    conn.close()

    # Prepare chart data as Python lists
    chart_data = {
        'vehicle_names': [c['vehicle_name'] for c in fare_comparisons],
        'booked_fares': [float(c['booked_fare']) for c in fare_comparisons],
        'current_fares': [float(c['current_fare']) for c in fare_comparisons],
        'base_fares': [float(c['base_fare']) for c in fare_comparisons]
    }

    return render_template("fare_comparison.html",
                         fare_comparisons=fare_comparisons,
                         chart_data=chart_data,
                         total_savings=round(total_savings, 2),
                         total_difference=round(total_difference, 2),
                         total_base_fare=round(total_base_fare, 2),
                         total_paid_amount=round(total_paid_amount, 2))


