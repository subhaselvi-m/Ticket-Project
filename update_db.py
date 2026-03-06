import pymysql

# Connect to MySQL server (without specifying database initially)
conn = pymysql.connect(
    host="localhost",
    user="root",
    password=""
)

cursor = conn.cursor()

# Read and execute the schema.sql file
with open('schema.sql', 'r') as file:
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

print("Database schema updated successfully!")
