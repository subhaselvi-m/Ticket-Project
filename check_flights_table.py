import pymysql

def check_flights_table():
    try:
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="",
            database="ticket_fare",
            cursorclass=pymysql.cursors.DictCursor
        )
        cursor = conn.cursor()

        # Check if payable_amount column exists
        cursor.execute("DESCRIBE flights")
        columns = cursor.fetchall()
        column_names = [col['Field'] for col in columns]

        if 'payable_amount' in column_names:
            print("payable_amount column exists in flights table")
        else:
            print("payable_amount column does NOT exist in flights table")
            print("Available columns:", column_names)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    check_flights_table()
