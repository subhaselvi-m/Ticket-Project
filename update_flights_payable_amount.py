import pymysql

def update_flights_payable_amount():
    try:
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="",
            database="ticket_fare",
            cursorclass=pymysql.cursors.DictCursor
        )
        cursor = conn.cursor()

        # Add payable_amount column to flights table if it doesn't exist
        try:
            cursor.execute("""
                ALTER TABLE flights ADD COLUMN payable_amount DECIMAL(10,2) AFTER base_fare
            """)
            print("Added payable_amount column to flights table")
        except pymysql.err.OperationalError as e:
            if "Duplicate column name" in str(e):
                print("payable_amount column already exists in flights table")
            else:
                raise e

        # Set default payable_amount to base_fare for existing flights
        cursor.execute("""
            UPDATE flights SET payable_amount = base_fare WHERE payable_amount IS NULL
        """)
        print("Updated payable_amount for existing flights")

        conn.commit()
        print("Flights payable_amount update completed successfully")

    except Exception as e:
        print(f"Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    update_flights_payable_amount()
