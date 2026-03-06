import pymysql

# Connect to the database
conn = pymysql.connect(
    host="localhost",
    user="root",
    password="",
    database="ticket_fare"
)

cursor = conn.cursor()

# Read and execute the add_fare_columns.sql file
with open('add_fare_columns.sql', 'r') as file:
    sql_script = file.read()

# Split the script into individual statements
statements = sql_script.split(';')

for statement in statements:
    statement = statement.strip()
    if statement:
        try:
            cursor.execute(statement)
            print(f"Executed: {statement[:50]}...")
        except Exception as e:
            print(f"Error executing statement: {e}")

conn.commit()
cursor.close()
conn.close()

print("Fare columns added and updated successfully!")
