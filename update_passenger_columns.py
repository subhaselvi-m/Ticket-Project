from db.db import get_db_connection

def update_database():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Add age column if not exists
        try:
            cursor.execute("ALTER TABLE bookings ADD COLUMN age INT")
            print("✅ Age column added to bookings table")
        except Exception as e:
            if "Duplicate column name" in str(e):
                print("ℹ️ Age column already exists")
            else:
                raise e

        # Add gender column if not exists
        try:
            cursor.execute("ALTER TABLE bookings ADD COLUMN gender VARCHAR(10)")
            print("✅ Gender column added to bookings table")
        except Exception as e:
            if "Duplicate column name" in str(e):
                print("ℹ️ Gender column already exists")
            else:
                raise e

        conn.commit()
        print("✅ Database updated successfully")
    except Exception as e:
        print(f"❌ Error updating database: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    update_database()
