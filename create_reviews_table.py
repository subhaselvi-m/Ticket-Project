import pymysql

# Database connection
conn = pymysql.connect(
    host='localhost',
    user='root',
    password='',  # Add your password if needed
    database='ticket_fare'
)

cursor = conn.cursor()

# Create reviews table
create_table_query = """
CREATE TABLE IF NOT EXISTS reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    booking_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    mode ENUM('bus', 'train', 'flight') NOT NULL,
    rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
    review_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (booking_id) REFERENCES bookings(id)
);
"""

try:
    cursor.execute(create_table_query)
    conn.commit()
    print("Reviews table created successfully!")
except Exception as e:
    print(f"Error creating table: {e}")
finally:
    cursor.close()
    conn.close()
