import pymysql
from db.db import get_db_connection

def add_security_columns():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Add security_question column
        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN security_question VARCHAR(255)
        """)
        print("Added security_question column")

        # Add security_answer column
        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN security_answer VARCHAR(255)
        """)
        print("Added security_answer column")

        conn.commit()
        print("Security columns added successfully!")

    except pymysql.Error as e:
        print(f"Error: {e}")
        conn.rollback()

    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    add_security_columns()
