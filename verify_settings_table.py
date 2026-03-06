import pymysql
from db.db import get_db_connection

def verify_settings_table():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Check if settings table exists
        cursor.execute("SHOW TABLES LIKE 'settings'")
        result = cursor.fetchone()
        if result:
            print("Settings table exists.")

            # Check if holiday_mode setting exists
            cursor.execute("SELECT * FROM settings WHERE key_name = 'holiday_mode'")
            holiday_row = cursor.fetchone()
            if holiday_row:
                print(f"Holiday mode setting found: {holiday_row}")
            else:
                print("Holiday mode setting not found, inserting default.")
                cursor.execute("INSERT INTO settings (key_name, value) VALUES ('holiday_mode', '0')")
                conn.commit()
                print("Default holiday_mode setting inserted.")
        else:
            print("Settings table does not exist.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    verify_settings_table()
