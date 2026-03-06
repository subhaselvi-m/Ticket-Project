from flask import Blueprint, render_template, request, redirect, session, flash, url_for, jsonify
from datetime import date
from db.db import get_db_connection
from utils import login_required, get_table_name, predict_fare
import random

booking_bp = Blueprint('booking', __name__)

@booking_bp.route("/passenger-details", methods=["GET", "POST"])
@login_required
def passenger_details():
    if request.method == "POST":
        session['p_name'] = request.form.get('name')
        session['p_age'] = request.form.get('age')
        session['p_gender'] = request.form.get('gender')
        return redirect(url_for('booking.mode_select'))
    return render_template("passenger/passenger_details.html")

@booking_bp.route("/mode")
@login_required
def mode_select():
    return render_template("mode_select.html")

@booking_bp.route("/trip-details/<mode>", methods=["GET", "POST"])
@login_required
def trip_details(mode):
    session['mode'] = mode
    if request.method == "POST":
        session["source"] = request.form.get("source")
        session["destination"] = request.form.get("destination")
        session["travel_date"] = request.form.get("travel_date")
        return redirect(url_for('booking.vehicles', mode=mode))
    cities = ["Tirunelveli", "Chennai", "Madurai", "Bangalore", "Coimbatore"]
    return render_template(f"trip/trip_details_{mode}.html", cities=cities, today=date.today(), mode=mode)

@booking_bp.route("/vehicles/<mode>")
def vehicles(mode):
    source = session.get("source")
    destination = session.get("destination")
    t_date = session.get("travel_date")
    if not source or not destination: return redirect(url_for("booking.mode_select"))

    table = get_table_name(mode)
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM {} WHERE source=%s AND destination=%s".format(table), (source, destination))
    vehicles_list = cursor.fetchall()

    for v in vehicles_list:
        v["dynamic_fare"] = predict_fare(v.get("base_fare"), v.get("seats_total"), v.get("seats_available"), t_date)
        v["seats_booked"] = (v.get("seats_total") or 0) - (v.get("seats_available") or 0)
        # For trains, set sl_fare and tatkal_fare from database
        if mode == 'train':
            base_fare = float(v.get("base_fare") or 0)
            v["sl_fare"] = float(v.get("sl_fare") or base_fare)
            v["tatkal_fare"] = float(v.get("tatkal_fare") or (base_fare * 1.2))

    cursor.close()
    conn.close()
    return render_template("vehicle/vehicle_list.html", vehicles=vehicles_list, mode=mode, source=source, destination=destination)

@booking_bp.route("/select-seat/<mode>/<int:vehicle_id>")
@login_required
def select_seat(mode, vehicle_id):
    fare = request.args.get('fare', 500)
    session.update({"current_fare": fare, "vehicle_id": vehicle_id, "mode": mode})

    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Database-il irunthu real-ah book aana seats-ai edukkirom
    cursor.execute("SELECT seat, gender, user_id FROM bookings WHERE vehicle_id=%s AND mode=%s", (vehicle_id, mode))
    booked_seats = {row['seat']: {'gender': row['gender'], 'is_mine': (row['user_id'] == session['user_id'])} for row in cursor.fetchall()}

    # 2. REAL LOOK KAATTA: Sila random seats-ai 'Already Booked' maathiri kaatta logic
    # Inga 'L' (Lower), 'U' (Upper) mix panni sila seat names
    random_test_seats = ['L1A', 'L3B', 'L5C', 'U2A', 'U6B', 'U8C', 'L9A', 'U4A']

    for s in random_test_seats:
        if s not in booked_seats: # Oru velai antha seat real-ah book aagala-naa mattum
            # Random-ah Male or Female assign panrom
            test_gender = random.choice(['Male', 'Female'])
            booked_seats[s] = {'gender': test_gender, 'is_mine': False}

    cursor.close()
    conn.close()

    # User-oda gender-ai session-la irunthu edukkirom (Safety logic-kkaga)
    user_gender = session.get('gender', 'Female')

    return render_template("seats/seat_selection.html",
                           booked_seats=booked_seats,
                           user_gender=user_gender,
                           mode=mode,
                           vehicle_id=vehicle_id,
                           fare=fare)

@booking_bp.route("/confirm-seat", methods=["POST"])
@login_required
def confirm_seat():
    seat_data = request.form.get("selected_seats")
    if not seat_data:
        flash("Please select at least one seat", "warning")
        return redirect(url_for('booking.select_seat', mode=session['mode'], vehicle_id=session['vehicle_id']))

    session["seats"] = seat_data.split(",")
    # Seat confirm aana udane Passenger Info-vuku redirect aagum
    return redirect(url_for("booking.passenger_info"))

@booking_bp.route("/passenger-info", methods=["GET", "POST"])
@login_required
def passenger_info():
    mode = session.get("mode")
    seats = session.get("seats", [])
    source = session.get('source')
    destination = session.get('destination')

    # Handle direct access for trains (skip seat selection)
    if request.method == "GET" and mode == "train":
        vehicle_id = request.args.get('vehicle_id')
        fare = request.args.get('fare')
        if vehicle_id and fare:
            session['vehicle_id'] = int(vehicle_id)
            session['current_fare'] = float(fare)
            session['seats'] = ['1']  # dummy seat for trains
            seats = session['seats']

    # --- STOP DETAILS DICTIONARY ---
    all_stops = {
        "Chennai": ["Koyambedu", "Tambaram", "Guindy", "Perungalathur"],
        "Madurai": ["Mattuthavani", "Periyar Bus Stand", "Arappalayam"],
        "Coimbatore": ["Gandhipuram", "Singanallur", "Ukkadam", "Omni Bus Stand"],
        "Salem": ["New Bus Stand", "Kondalampatti", "AVR Circle"],
        "Trichy": ["Central Bus Stand", "Chatram Bus Stand", "Thillai Nagar"],
        "Tirunelveli": ["Palayamkottai", "Tirunelveli Junction", "New Bus Stand"],
        "Bangalore": ["Majestic", "Kengeri", "Yeshwanthpur" ],

    }

    if request.method == "POST":
        # Form data-vai collect seiyuthal
        names = request.form.getlist("name[]")
        ages = request.form.getlist("age[]")
        genders = request.form.getlist("gender[]")

        passengers = []
        for i in range(len(names)):
            passengers.append({
                "name": names[i],
                "age": ages[i],
                "gender": genders[i],
                "seat": seats[i] if i < len(seats) else "N/A"
            })

        session["passenger_list"] = passengers

        # Bus-ukku mattum pickup/drop save seiyuthal
        if mode == 'bus':
            session["pickup"] = request.form.get("pickup")
            session["drop"] = request.form.get("drop")

        # Total Fare Calculate: (Single Seat Fare * Number of Passengers)
        total_fare = float(session.get("current_fare", 500)) * len(passengers)

        return redirect(url_for("booking.review_journey"))

    # GET logic: Sariyaana stops-ai select seiyuthal
    # Oru velai dictionary-il oor illaiyenral default-aaga Bypass/Junction kaattum
    pickup_stops = all_stops.get(source, [f"{source} Bypass", f"{source} Junction"])
    drop_stops = all_stops.get(destination, [f"{destination} Town", f"{destination} Main Stand"])

    # Session-la irunthu details-ai edukkirom
    p_data = {
        'name': session.get('p_name', ''),
        'age': session.get('p_age', ''),
        'gender': session.get('p_gender', '')
    }

    return render_template("passenger/passenger_info.html",
                           mode=mode,
                           seats=seats,
                           pickup_stops=pickup_stops,
                           drop_stops=drop_stops,
                           passenger=p_data)

@booking_bp.route('/get_passenger_details/<int:booking_id>')
@login_required
def get_passenger_details(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT passenger_name, age, gender FROM bookings WHERE id=%s AND user_id=%s", (booking_id, session['user_id']))
    booking = cursor.fetchone()
    cursor.close()
    conn.close()

    if booking:
        return jsonify({
            'success': True,
            'name': booking['passenger_name'],
            'age': booking['age'],
            'gender': booking['gender']
        })
    else:
        return jsonify({'success': False, 'message': 'Invalid Booking ID'})

@booking_bp.route("/review_journey", methods=["GET", "POST"])
@login_required
def review_journey():
    # Check if required session variables are set
    if not session.get("passenger_list") or not session.get("vehicle_id") or not session.get("mode"):
        flash("Please complete the booking process first.", "warning")
        return redirect(url_for("booking.passenger_details"))

    # Inga unga logic padi num1=6, num2=8 nu iruku nu veipom
    num1 = 6
    num2 = 8
    correct_answer = num1 + num2

    if request.method == "POST":
        user_answer = request.form.get('security_answer')

        # Check if answer is correct
        if user_answer and int(user_answer) == correct_answer:
            # Correct answer - Payment page-ku poga vaikalam
            total_fare = float(session.get("current_fare", 500)) * len(session.get("passenger_list", []))
            return redirect(url_for("booking.payment", fare=int(total_fare)))
        else:
            # Wrong answer - Flash message kaati reload pannuvom
            flash("Wrong Security Answer! Please try again.", "danger")
            return redirect(url_for('booking.review_journey'))

    # Total Fare Calculate: (Single Seat Fare * Number of Passengers)
    total_fare = float(session.get("current_fare", 500)) * len(session.get("passenger_list", []))
    session["total_fare"] = total_fare

    # Get vehicle details
    conn = get_db_connection()
    cursor = conn.cursor()
    table = "buses" if session.get("mode") == "bus" else "trains" if session.get("mode") == "train" else "flights"
    cursor.execute(f"SELECT * FROM {table} WHERE id=%s", (session.get("vehicle_id"),))
    vehicle = cursor.fetchone()
    cursor.close()
    conn.close()

    return render_template("booking/review_journey.html",
                           vehicle=vehicle,
                           passengers=session.get("passenger_list", []),
                           mode=session.get("mode"),
                           source=session.get("source"),
                           destination=session.get("destination"),
                           travel_date=session.get("travel_date"),
                           pickup=session.get("pickup"),
                           drop=session.get("drop"),
                           current_fare=session.get("current_fare", 500),
                           n1=num1,
                           n2=num2)

@booking_bp.route("/payment/<int:fare>", methods=["GET", "POST"])
@login_required
def payment(fare):
    if request.method == "POST":
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            passengers = session.get("passenger_list", [])
            seats = session.get("seats", [])

            last_bid = None
            for i in range(len(passengers)):
                seat_no = seats[i] if i < len(seats) else "N/A"
                cursor.execute("""
                    INSERT INTO bookings (user_id, vehicle_id, mode, seat, fare, passenger_name, age, gender, pickup_point, drop_point, booking_time, total_fare)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), %s)
                """, (session["user_id"], session["vehicle_id"], session["mode"], seat_no,
                      session.get("current_fare"), passengers[i]['name'], passengers[i]['age'], passengers[i]['gender'],
                      session.get("pickup"), session.get("drop"), fare))

                # Database generate cheytha ID capture cheyyunnu
                last_bid = cursor.lastrowid

            # --- ITHU VALARE MUKKHYAMAANU ---
            session["last_bid"] = last_bid  # Session-il save cheyyunnu
            session["final_paid_fare"] = fare
            session.modified = True

            conn.commit()
            return redirect(url_for("booking.payment_success"))
        except Exception as e:
            conn.rollback()
            return f"Error: {e}"
        finally:
            cursor.close()
            conn.close()

    # Calculate discount for GET request
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as booking_count FROM bookings WHERE user_id = %s", (session['user_id'],))
    booking_row = cursor.fetchone()
    user_bookings = booking_row['booking_count'] if booking_row else 0
    cursor.close()
    conn.close()

    # Calculate discount based on booking history
    discount_amt = 0
    if user_bookings >= 10:
        discount_amt = 150  # ₹150 discount for loyal users
    elif user_bookings >= 5:
        discount_amt = 100  # ₹100 discount
    elif user_bookings >= 2:
        discount_amt = 50   # ₹50 discount

    # Calculate base fare and final amount
    base_fare = 1000  # Example base fare
    final_amt = max(0, fare - discount_amt)

    return render_template("payment/payment.html",
                           fare=fare,
                           base_fare=base_fare,
                           discount_amt=discount_amt,
                           final_amt=final_amt,
                           loyalty_score=user_bookings)

@booking_bp.route("/payment-success")
@login_required
def payment_success():
    # Check if there's a recent booking in session
    if "last_bid" in session and "final_paid_fare" in session:
        bid = session["last_bid"]
        fare = session["final_paid_fare"]
        mode = session.get("mode", 'bus')
        vehicle_id = session.get("vehicle_id", 0)
    else:
        # No recent booking, redirect to home
        flash("Please complete the booking process first.", "warning")
        return redirect(url_for("welcome"))

    # Intha details HTML-ilekku ayaykkunnu
    return render_template("payment/payment_success.html", booking_id=bid, fare=fare, mode=mode, vehicle_id=vehicle_id)

@booking_bp.route("/submit-review/<int:booking_id>", methods=["GET", "POST"])
@login_required
def submit_review(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if booking exists and belongs to user
    cursor.execute("SELECT * FROM bookings WHERE id=%s AND user_id=%s", (booking_id, session['user_id']))
    booking = cursor.fetchone()
    if not booking:
        flash("Booking not found or access denied.", "danger")
        return redirect(url_for("tickets.booking_history"))

    # Check if review already exists
    cursor.execute("SELECT * FROM reviews WHERE booking_id=%s AND user_id=%s", (booking_id, session['user_id']))
    existing_review = cursor.fetchone()
    if existing_review:
        flash("You have already submitted a review for this booking.", "warning")
        return redirect(url_for("tickets.booking_history"))

    if request.method == "POST":
        rating = request.form.get("rating")
        review_text = request.form.get("review_text")

        if not rating or not rating.isdigit() or not (1 <= int(rating) <= 5):
            flash("Please provide a valid rating (1-5).", "danger")
            return redirect(request.url)

        try:
            cursor.execute("""
                INSERT INTO reviews (user_id, booking_id, vehicle_id, mode, rating, review_text)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (session['user_id'], booking_id, booking['vehicle_id'], booking['mode'], int(rating), review_text))
            conn.commit()
            flash("Thank you for your review!", "success")
            return redirect(url_for("tickets.booking_history"))
        except Exception as e:
            conn.rollback()
            flash(f"Error submitting review: {e}", "danger")
        finally:
            cursor.close()
            conn.close()

    # Get vehicle details for display
    table = "buses" if booking['mode'] == "bus" else "trains" if booking['mode'] == "train" else "flights"
    cursor.execute(f"SELECT name FROM {table} WHERE id=%s", (booking['vehicle_id'],))
    vehicle = cursor.fetchone()
    cursor.close()
    conn.close()

    return render_template("booking/submit_review.html", booking=booking, vehicle=vehicle)
