import mysql.connector

# Connect to the database
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="ticket_fare"
)

cursor = conn.cursor()

try:
    # Add status column to bookings table
    cursor.execute("""
        ALTER TABLE bookings
        ADD COLUMN status ENUM('active', 'cancelled') DEFAULT 'active'
    """)
    print("Status column added successfully!")

    # Update existing bookings to have active status
    cursor.execute("UPDATE bookings SET status = 'active'")
    print("Existing bookings updated to active status!")

    conn.commit()
    print("Database updated successfully!")

except Exception as e:
    print(f"Error: {e}")
    conn.rollback()

finally:
    cursor.close()
    conn.close()
