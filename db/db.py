import pymysql
from pymysql import Connection

def get_db_connection() -> Connection:
    """Get a database connection with proper configuration."""
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="ticket_fare",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,  # Disable autocommit for better transaction control
        charset='utf8mb4'
    )
