import pymysql
from db.db import get_db_connection

def create_settings_table():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create settings table if it doesn't exist
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS settings (
        id INT AUTO_INCREMENT PRIMARY KEY,
        key_name VARCHAR(255) UNIQUE NOT NULL,
        value VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    );
    """

    try:
        cursor.execute(create_table_sql)
        conn.commit()
        print("Settings table created successfully.")
    except Exception as e:
        print(f"Error creating settings table: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    create_settings_table()
