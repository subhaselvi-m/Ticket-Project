import pymysql

# Connect to MySQL server and database
conn = pymysql.connect(
    host="localhost",
    user="root",
    password="",
    database="ticket_fare"
)

cursor = conn.cursor()

# Update flight fares to at least 5000 rupees
update_query = "UPDATE flights SET base_fare = 5000.00 WHERE base_fare < 5000.00"

try:
    cursor.execute(update_query)
    print(f"Updated {cursor.rowcount} flight fares to 5000 rupees.")
except Exception as e:
    print(f"Error updating fares: {e}")

conn.commit()
cursor.close()
conn.close()

print("Flight fares updated successfully!")
