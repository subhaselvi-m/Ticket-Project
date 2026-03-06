from functools import wraps
from flask import session, redirect, url_for
from datetime import date, datetime
import random
import joblib
from db.db import get_db_connection

# ================= LOAD ML MODEL =================
try:
    model = joblib.load("ml/fare_model.pkl")
except Exception as e:
    print(f"Model Load Error: {e}")
    model = None

# ================= HELPER FUNCTIONS =================

def get_table_name(mode):
    """Safely get table name based on mode."""
    table_map = {
        'bus': 'buses',
        'train': 'trains',
        'flight': 'flights'
    }
    return table_map.get(mode, 'buses')

def predict_fare(base, total, available, travel_date_str):
    try:
        base = float(base or 500.0)
        total = int(total or 40)
        available = int(available or total)

        # Check holiday mode from database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key_name = 'holiday_mode'")
        holiday_row = cursor.fetchone()
        holiday_mode = holiday_row['value'] == '1' if holiday_row else False
        cursor.close()
        conn.close()

        if not travel_date_str:
            travel_date = date.today()
            weekend = 0
            festival = 0
        elif travel_date_str == 'weekend':
            travel_date = date.today()
            weekend = 1
            festival = 0
        elif travel_date_str == 'festival':
            travel_date = date.today()
            weekend = 0
            festival = 1
        elif travel_date_str == 'festival_normal':
            travel_date = date.today()
            weekend = 0
            festival = 0  # Normal fare during festival period
        else:
            travel_date = datetime.strptime(travel_date_str, '%Y-%m-%d').date()
            weekend = 1 if travel_date.weekday() >= 5 else 0
            festival = 0

        today = date.today()
        days_left = (travel_date - today).days
        booked = total - available
        demand = booked / total if total > 0 else 0

        # Apply specific multipliers based on conditions
        multiplier = 1.0  # base

        # Festival/Holiday mode affects all fares - even normal fares get festival increase
        if holiday_mode or festival:
            # During festival periods, ALL fares increase to festival levels
            multiplier = random.uniform(2.0, 2.5)
        elif weekend:
            # Weekend: 1.2 to 1.5x
            multiplier = random.uniform(1.2, 1.5)
        elif days_left <= 1:
            # Last minute: 1.8x
            multiplier = 1.8
        # Normal weekdays: base (1.0)

        # Adjust based on demand
        if demand > 0.8:  # High demand
            multiplier *= 1.2
        elif demand > 0.5:  # Medium demand
            multiplier *= 1.1

        predicted_fare = base * multiplier

        # Fallback to ML model if available and reasonable
        # Temporarily disabled for admin dashboard demo to ensure reasonable fares
        # if model and not holiday_mode:
        #     try:
        #         features = [[base, total, booked, float(demand), int(days_left), int(weekend), int(festival)]]
        #         ml_prediction = model.predict(features)[0]
        #         # Use ML prediction if it's within 20% of our calculated fare
        #         if abs(ml_prediction - predicted_fare) / predicted_fare < 0.2:
        #             predicted_fare = float(ml_prediction)
        #     except:
        #         pass

        return round(predicted_fare, 2)
    except Exception as e:
        print(f"Fare prediction error: {e}")
        return base

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.user_login"))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "admin" not in session:
            return redirect(url_for("admin.admin_login"))
        return f(*args, **kwargs)
    return decorated_function
