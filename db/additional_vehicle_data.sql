-- Additional vehicles to ensure 3 vehicles per route for all modes

-- Additional Buses
INSERT INTO buses (name, source, destination, departure_time, arrival_time, base_fare, seats_total, seats_available, service, number) VALUES
('RedBus Premium', 'Chennai', 'Coimbatore', '19:00:00', '01:00:00', 500.00, 50, 45, 'AC', 'RB123'),
('SRS Travels AC', 'Madurai', 'Bangalore', '18:00:00', '02:00:00', 600.00, 40, 35, 'AC', 'SRS456'),
('Parveen Travels', 'Madurai', 'Coimbatore', '17:00:00', '21:00:00', 250.00, 45, 40, 'AC', 'PT789'),
('KPN Travels AC', 'Tirunelveli', 'Bangalore', '20:00:00', '06:00:00', 900.00, 35, 30, 'AC', 'KPN012'),
('SETC AC Volvo', 'Tirunelveli', 'Coimbatore', '18:00:00', '01:00:00', 450.00, 50, 45, 'AC', 'SETC345'),
('TNSTC AC', 'Tirunelveli', 'Madurai', '17:00:00', '19:30:00', 200.00, 45, 40, 'AC', 'TNSTC678');

-- Additional Trains
INSERT INTO trains (name, source, destination, departure_time, arrival_time, base_fare, seats_total, seats_available, service, number, quota) VALUES
('Intercity Express', 'Chennai', 'Coimbatore', '18:00:00', '00:00:00', 400.00, 110, 105, 'Express', '12675', 'AC Chair Car'),
('Mysore Express', 'Madurai', 'Bangalore', '20:00:00', '08:00:00', 550.00, 120, 115, 'Express', '16236', 'General'),
('Coimbatore Express', 'Madurai', 'Coimbatore', '18:00:00', '22:00:00', 250.00, 100, 95, 'Express', '16618', 'AC 3-Tier'),
('Island Express', 'Tirunelveli', 'Bangalore', '17:00:00', '07:00:00', 650.00, 110, 105, 'Express', '16526', 'AC 2-Tier'),
('Pearl City Express', 'Tirunelveli', 'Coimbatore', '16:00:00', '00:00:00', 450.00, 100, 95, 'Express', '12694', 'General'),
('Vaigai Express', 'Tirunelveli', 'Madurai', '18:00:00', '20:30:00', 150.00, 90, 85, 'Express', '12636', 'AC Chair Car');

-- Additional Flights
INSERT INTO flights (name, source, destination, departure_time, arrival_time, base_fare, seats_total, seats_available, service, number, class) VALUES
('GoAir', 'Chennai', 'Coimbatore', '18:00:00', '19:15:00', 2800.00, 150, 145, 'Domestic', 'G8123', 'Economy'),
('Vistara', 'Madurai', 'Bangalore', '16:00:00', '18:00:00', 3300.00, 170, 165, 'Domestic', 'UK234', 'Business'),
('AirAsia', 'Madurai', 'Coimbatore', '15:00:00', '16:15:00', 2500.00, 160, 155, 'Domestic', 'AK345', 'Economy'),
('GoAir', 'Tirunelveli', 'Bangalore', '12:00:00', '14:30:00', 3600.00, 150, 145, 'Domestic', 'G8456', 'Economy'),
('Vistara', 'Tirunelveli', 'Coimbatore', '16:00:00', '17:45:00', 2900.00, 170, 165, 'Domestic', 'UK567', 'Business'),
('AirAsia', 'Tirunelveli', 'Madurai', '14:00:00', '14:45:00', 2000.00, 160, 155, 'Domestic', 'AK678', 'Economy');
