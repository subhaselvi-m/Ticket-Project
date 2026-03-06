from db import get_db_connection
import random

def update_live_location():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Chennai to Madurai range-kulla random coordinates
    # Lat: 9.9 to 13.0 | Lng: 78.1 to 80.2
    
    cursor.execute("SELECT id FROM buses")
    bus_ids = cursor.fetchall()

    for (bus_id,) in bus_ids:
        new_lat = round(random.uniform(9.92, 13.08), 4)
        new_lng = round(random.uniform(78.11, 80.27), 4)
        
        cursor.execute("""
            UPDATE buses 
            SET current_lat = %s, current_lng = %s 
            WHERE id = %s
        """, (new_lat, new_lng, bus_id))

    conn.commit()
    cursor.close()
    conn.close()
    print("✅ All bus locations updated in DB!")
from flask import send_file
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io
@app.route("/download-ticket/<int:bid>")
@login_required
def generate_pdf(bid):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # 1. Base Booking Fetch (Exact Fare: 639 vara ithu thaan mukhkiyam)
    cursor.execute("SELECT * FROM bookings WHERE id = %s AND user_id = %s", (bid, session["user_id"]))
    base_booking = cursor.fetchone()

    if not base_booking:
        cursor.close()
        conn.close()
        return "Ticket not found", 404

    # 2. Get All Passengers in this group
    cursor.execute("""
        SELECT * FROM bookings 
        WHERE user_id=%s AND vehicle_id=%s AND booking_time=%s AND mode=%s
    """, (base_booking["user_id"], base_booking["vehicle_id"], base_booking["booking_time"], base_booking["mode"]))
    all_rows = cursor.fetchall()

    mode = base_booking["mode"]
    table = "buses" if mode == "bus" else "trains" if mode == "train" else "flights"
    
    # 3. Vehicle & User details
    cursor.execute(f"SELECT * FROM {table} WHERE id=%s", (base_booking["vehicle_id"],))
    v = cursor.fetchone()
    cursor.execute("SELECT phone FROM users WHERE id=%s", (base_booking["user_id"],))
    user = cursor.fetchone()
    
    cursor.close()
    conn.close()

    # Data Prep
    passenger_names = ", ".join([r.get("passenger_name", "N/A") for r in all_rows])
    seat_numbers = ", ".join([r.get("seat", "N/A") for r in all_rows])
    total_fare = base_booking.get("fare", 0) # Database-ilirunthu direct fare (e.g., 639)
    travel_date = session.get("travel_date", "2026-01-28")

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)

    # ---------------------------------------------------------
    # BUS DESIGN (Purple Theme - Like your Image)
    # ---------------------------------------------------------
    if mode == "bus":
        p.setFillColor(colors.HexColor("#6c5ce7"))
        p.rect(50, 680, 512, 100, fill=True, stroke=False)
        p.setFillColor(colors.white)
        p.setFont("Helvetica-Bold", 18)
        p.drawString(70, 740, f"{v['source']} - {v['destination']}")
        p.setFont("Helvetica", 11)
        p.drawString(70, 720, f"Departure: {v.get('start_time')} | {travel_date}")
        
        p.setFillColor(colors.black)
        p.setFont("Helvetica-Bold", 15)
        p.drawCentredString(306, 650, f"{v['name'].upper()} (BUS SERVICE)")
        
        y = 600
        p.setFont("Helvetica-Bold", 11)
        p.drawString(70, y, f"Passenger(s): {passenger_names}")
        p.drawRightString(542, y, f"Seat(s): {seat_numbers}")
        y -= 25
        p.setFont("Helvetica", 11)
        p.drawString(70, y, f"Pickup: {base_booking.get('pickup_point', 'N/A')}")
        p.drawRightString(542, y, f"Drop: {base_booking.get('drop_point', 'N/A')}")
        y -= 25
        p.drawString(70, y, f"Bus Number: {v.get('number', 'N/A')}")
        p.drawRightString(542, y, f"Ticket ID: BUS{bid}")

    # ---------------------------------------------------------
    # TRAIN DESIGN (IRCTC Blue Theme)
    # ---------------------------------------------------------
    elif mode == "train":
        p.setFillColor(colors.HexColor("#003366"))
        p.rect(50, 710, 512, 70, fill=True, stroke=False)
        p.setFillColor(colors.white)
        p.setFont("Helvetica-Bold", 16)
        p.drawString(70, 740, "Electronic Reservation Slip (ERS)")
        
        p.setFillColor(colors.black)
        p.setFont("Helvetica-Bold", 14)
        p.drawString(70, 680, f"Train Name: {v['name']} ({v.get('number', 'N/A')})")
        
        y = 650
        p.setFont("Helvetica", 11)
        p.drawString(70, y, f"Source: {v['source']}")
        p.drawRightString(542, y, f"Destination: {v['destination']}")
        y -= 20
        p.drawString(70, y, f"PNR: {''.join(random.choices('0123456789', k=10))}")
        p.drawRightString(542, y, f"Quota: {v.get('quota', 'General')}")
        y -= 30
        p.setFont("Helvetica-Bold", 11)
        p.drawString(70, y, f"Passengers: {passenger_names}")
        y -= 20
        p.drawString(70, y, f"Seat(s): {seat_numbers}")

    # ---------------------------------------------------------
    # FLIGHT DESIGN (Boarding Pass Yellow/Orange Theme)
    # ---------------------------------------------------------
    else:
        p.setFillColor(colors.HexColor("#f39c12"))
        p.rect(50, 700, 512, 80, fill=True, stroke=False)
        p.setFillColor(colors.black)
        p.setFont("Helvetica-Bold", 18)
        p.drawString(70, 745, "AIRLINES BOARDING PASS")
        
        y = 660
        p.setFont("Helvetica-Bold", 14)
        p.drawString(70, y, f"Flight: {v['name']}")
        p.drawRightString(542, y, f"Class: {v.get('class', 'Economy')}")
        y -= 30
        p.setFont("Helvetica", 11)
        p.drawString(70, y, f"From: {v['source']}  ➔  To: {v['destination']}")
        y -= 25
        p.drawString(70, y, f"Passenger(s): {passenger_names}")
        p.drawRightString(542, y, f"Seat(s): {seat_numbers}")

    # ---------------------------------------------------------
    # COMMON FOOTER (Fare, Valid Button, and Thanks)
    # ---------------------------------------------------------
    p.setDash(1, 2)
    p.line(70, 500, 542, 500)
    p.setDash()
    
    p.setFont("Helvetica-Bold", 14)
    p.drawRightString(542, 470, f"Total Amount Paid: Rs. {total_fare}")
    
    # Valid Ticket Box
    p.setFillColor(colors.HexColor("#27ae60") if mode == "train" else colors.HexColor("#6c5ce7"))
    p.rect(180, 410, 250, 35, fill=True, stroke=False)
    p.setFillColor(colors.white)
    p.drawCentredString(305, 423, "VALID DIGITAL TICKET")

    # Thanks Msg
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Oblique", 10)
    p.drawCentredString(306, 380, "Thank you for choosing our service! Have a safe journey.")
    p.drawCentredString(306, 365, f"Contact Support: {user['phone']}")

    p.showPage()
    p.save()
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name=f"{mode}_ticket_{bid}.pdf", mimetype="application/pdf")
    
if __name__ == "__main__":
    update_live_location()