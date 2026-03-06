"""
Script to generate sample booking data for Q1, Q2, Q3, Q4 quarters
Run this script to populate the database with test data for quarterly revenue display
"""
import pymysql
from datetime import datetime, timedelta
import random

def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="ticket_fare",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
    )

def generate_quarterly_bookings():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get existing users and vehicles
    cursor.execute("SELECT id FROM users LIMIT 10")
    users = [row['id'] for row in cursor.fetchall()]
    
    cursor.execute("SELECT id FROM buses LIMIT 5")
    buses = [row['id'] for row in cursor.fetchall()]
    
    cursor.execute("SELECT id FROM trains LIMIT 5")
    trains = [row['id'] for row in cursor.fetchall()]
    
    cursor.execute("SELECT id FROM flights LIMIT 5")
    flights = [row['id'] for row in cursor.fetchall()]
    
    if not users:
        print("No users found. Creating sample users...")
        cursor.execute("INSERT INTO users (name, email, phone, password) VALUES ('Test User', 'test@example.com', '1234567890', 'password')")
        cursor.execute("SELECT id FROM users LIMIT 10")
        users = [row['id'] for row in cursor.fetchall()]
    
    if not buses and not trains and not flights:
        print("No vehicles found. Please run schema.sql first.")
        return
    
    current_year = datetime.now().year
    
    # Define quarters with date ranges
    quarters = [
        {'name': 'Q1', 'start': datetime(current_year, 1, 1), 'end': datetime(current_year, 3, 31), 'months': [1, 2, 3]},
        {'name': 'Q2', 'start': datetime(current_year, 4, 1), 'end': datetime(current_year, 6, 30), 'months': [4, 5, 6]},
        {'name': 'Q3', 'start': datetime(current_year, 7, 1), 'end': datetime(current_year, 9, 30), 'months': [7, 8, 9]},
        {'name': 'Q4', 'start': datetime(current_year, 10, 1), 'end': datetime(current_year, 12, 31), 'months': [10, 11, 12]},
    ]
    
    # Generate bookings for each quarter
    for quarter in quarters:
        # Generate 5-10 bookings per quarter
        num_bookings = random.randint(5, 10)
        
        for _ in range(num_bookings):
            # Random date within the quarter
            month = random.choice(quarter['months'])
            day = random.randint(1, 28)
            hour = random.randint(8, 20)
            minute = random.randint(0, 59)
            
            booking_time = datetime(current_year, month, day, hour, minute)
            
            # Random mode and vehicle
            mode = random.choice(['bus', 'train', 'flight'])
            
            if mode == 'bus' and buses:
                vehicle_id = random.choice(buses)
                fare = random.uniform(400, 800)
            elif mode == 'train' and trains:
                vehicle_id = random.choice(trains)
                fare = random.uniform(300, 1000)
            elif mode == 'flight' and flights:
                vehicle_id = random.choice(flights)
                fare = random.uniform(2000, 5000)
            else:
                continue
            
            user_id = random.choice(users)
            total_fare = fare
            
            try:
                cursor.execute("""
                    INSERT INTO bookings (user_id, vehicle_id, mode, fare, total_fare, booking_time, status)
                    VALUES (%s, %s, %s, %s, %s, %s, 'active')
                """, (user_id, vehicle_id, mode, fare, total_fare, booking_time))
            except Exception as e:
                print(f"Error inserting booking: {e}")
                continue
        
        print(f"Generated bookings for {quarter['name']} ({quarter['start'].strftime('%Y-%m-%d')} to {quarter['end'].strftime('%Y-%m-%d')})")
    
    # Verify the data
    cursor.execute("""
        SELECT 
            QUARTER(booking_time) as quarter,
            COUNT(*) as booking_count,
            SUM(total_fare) as total_revenue
        FROM bookings
        WHERE YEAR(booking_time) = %s
        GROUP BY QUARTER(booking_time)
        ORDER BY quarter
    """, (current_year,))
    
    print("\n" + "="*50)
    print(f"Quarterly Revenue Summary for {current_year}:")
    print("="*50)
    
    results = cursor.fetchall()
    for row in results:
        print(f"Q{row['quarter']}: {row['booking_count']} bookings, ₹{row['total_revenue']:.2f} revenue")
    
    cursor.close()
    conn.close()
    print("\nSample data generation complete!")

if __name__ == "__main__":
    generate_quarterly_bookings()
