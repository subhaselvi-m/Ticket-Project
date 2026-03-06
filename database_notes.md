# Database Details for Dynamic Ticket Fare Optimizer

## Database Name
- **Database Name**: `ticket_fare`

## Tables Overview
The database consists of the following tables:

1. **users**: Stores user information including name, email, phone, password, and creation timestamp.
2. **buses**: Stores bus details like name, source, destination, timings, fares, seats, service type, and number.
3. **trains**: Stores train details including name, source, destination, timings, fares, seats, service, number, and quota.
4. **flights**: Stores flight details such as name, source, destination, timings, fares, seats, service, number, and class.
5. **bookings**: Stores booking information linking users to vehicles, including seat, fare, passenger details, pickup/drop points, booking time, total fare, and status.

Note: There is no table named "enala" in the current schema. If you meant a different table or need to create one, please provide more details.

## Sample Data Inserted
The schema includes sample data for buses, trains, and flights:

### Buses Sample Data
- TNSTC Express: Chennai to Madurai, AC, 40 seats, base fare 500.00
- KSRTC Volvo: Bangalore to Chennai, AC, 45 seats, base fare 600.00
- SETC Semi Sleeper: Tirunelveli to Chennai, Non-AC, 50 seats, base fare 450.00

### Trains Sample Data
- Chennai Express: Chennai to Madurai, Express, 100 seats, base fare 300.00
- Kanyakumari Express: Tirunelveli to Chennai, Superfast, 120 seats, base fare 350.00
- Shatabdi Express: Bangalore to Chennai, Shatabdi, 80 seats, base fare 800.00

### Flights Sample Data
- Indigo Flight: Chennai to Bangalore, Domestic, 150 seats, base fare 2500.00
- Air India Express: Madurai to Chennai, Domestic, 160 seats, base fare 2200.00
- SpiceJet: Tirunelveli to Bangalore, Domestic, 140 seats, base fare 2800.00

## Installation and Setup Notes
To set up the database:

1. **Install MySQL**: Download and install MySQL from the official website (https://dev.mysql.com/downloads/mysql/). Follow the installation wizard.

2. **Create Database**: Run the schema.sql file to create the database and tables. You can do this via MySQL command line or a tool like phpMyAdmin.

3. **Python Dependencies**: Ensure you have pymysql installed. Run `pip install pymysql` in your Python environment.

4. **Database Connection**: The db.py file handles the connection. Update the credentials (host, user, password) if necessary.

5. **Run the Application**: Use the app.py to start the Flask application, which will interact with the database.

If you have additional data to insert or need modifications, let me know!
