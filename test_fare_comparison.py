#!/usr/bin/env python3
"""
Test script for fare comparison functionality
"""
import requests
import json
from db.db import get_db_connection

def setup_test_data():
    """Add test booking data for fare comparison testing"""
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Create a test user if not exists
        cursor.execute("""
            INSERT IGNORE INTO users (name, email, phone, password)
            VALUES ('Test User', 'test@example.com', '1234567890', 'testpass')
        """)

        # Get user ID
        cursor.execute("SELECT id FROM users WHERE email = 'test@example.com'")
        user = cursor.fetchone()
        user_id = user['id']

        # Add some test bookings
        test_bookings = [
            (user_id, 1, 'bus', 'A1', 550.00, 'John Doe', 'Chennai Central', 'Madurai Central', 1650.00),
            (user_id, 2, 'train', 'S1', 320.00, 'Jane Smith', None, None, 960.00),
            (user_id, 3, 'flight', '12A', 2650.00, 'Bob Johnson', None, None, 2650.00),
        ]

        for booking in test_bookings:
            cursor.execute("""
                INSERT INTO bookings (user_id, vehicle_id, mode, seat, fare, passenger_name, pickup_point, drop_point, total_fare)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, booking)

        conn.commit()
        print("Test data added successfully")
        return user_id

    except Exception as e:
        conn.rollback()
        print(f"Error setting up test data: {e}")
        return None
    finally:
        cursor.close()
        conn.close()

def test_fare_comparison():
    """Test the fare comparison page functionality"""
    print("Testing Fare Comparison Page...")

    # Setup test data
    user_id = setup_test_data()
    if not user_id:
        print("Failed to setup test data")
        return False

    # Since we can't simulate a full browser session easily, let's test the backend logic
    # by directly calling the database queries used in the fare_comparison route

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Test the query used in fare_comparison route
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
        """, (user_id,))

        bookings = cursor.fetchall()

        if not bookings:
            print("❌ No bookings found for test user")
            return False

        print(f"✅ Found {len(bookings)} bookings for test user")

        # Test fare comparison calculations
        fare_comparisons = []
        total_savings = 0
        total_difference = 0
        total_base_fare = 0
        total_paid_amount = 0

        import random
        for booking in bookings:
            # Handle None values for base_fare
            base_fare = booking['base_fare'] if booking['base_fare'] is not None else booking['booked_fare']

            # Simulate current fare variation
            variation = random.uniform(-0.1, 0.3)
            current_fare = float(base_fare) * (1 + variation)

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

        # Test chart data preparation
        chart_data = {
            'vehicle_names': json.dumps([c['vehicle_name'] for c in fare_comparisons]),
            'booked_fares': json.dumps([float(c['booked_fare']) for c in fare_comparisons]),
            'current_fares': json.dumps([float(c['current_fare']) for c in fare_comparisons]),
            'base_fares': json.dumps([float(c['base_fare']) for c in fare_comparisons])
        }

        print("✅ Fare comparison calculations completed")
        print(f"   - Total bookings: {len(fare_comparisons)}")
        print(f"   - Total savings: ₹{round(total_savings, 2)}")
        print(f"   - Total price difference: ₹{round(total_difference, 2)}")
        print(f"   - Chart data prepared: {len(chart_data)} datasets")

        # Test chart data JSON parsing (simulating frontend)
        try:
            parsed_vehicle_names = json.loads(chart_data['vehicle_names'])
            parsed_booked_fares = json.loads(chart_data['booked_fares'])
            parsed_current_fares = json.loads(chart_data['current_fares'])
            parsed_base_fares = json.loads(chart_data['base_fares'])

            assert len(parsed_vehicle_names) == len(fare_comparisons)
            assert len(parsed_booked_fares) == len(fare_comparisons)
            assert len(parsed_current_fares) == len(fare_comparisons)
            assert len(parsed_base_fares) == len(fare_comparisons)

            print("✅ Chart data JSON parsing successful")
        except Exception as e:
            print(f"❌ Chart data JSON parsing failed: {e}")
            return False

        # Clean up test data
        cursor.execute("DELETE FROM bookings WHERE user_id = %s", (user_id,))
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        conn.commit()

        print("✅ Test data cleaned up")
        return True

    except Exception as e:
        print(f"❌ Error during testing: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    success = test_fare_comparison()
    if success:
        print("\n🎉 Fare comparison functionality test PASSED!")
    else:
        print("\n❌ Fare comparison functionality test FAILED!")
