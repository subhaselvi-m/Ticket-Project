-- Comprehensive Vehicle Data for All Routes
-- Cities: Tirunelveli, Chennai, Madurai, Bangalore, Coimbatore

-- Clear existing data
DELETE FROM buses;
DELETE FROM trains;
DELETE FROM flights;

-- Insert comprehensive bus data (2-3 buses per route)
INSERT INTO buses (name, source, destination, departure_time, arrival_time, base_fare, seats_total, seats_available, service, number) VALUES
-- Tirunelveli to Chennai
('TNSTC Express AC', 'Tirunelveli', 'Chennai', '06:00:00', '12:00:00', 450.00, 40, 35, 'AC', 'TN01AB1234'),
('SETC Volvo Multi-Axle', 'Tirunelveli', 'Chennai', '14:00:00', '20:00:00', 500.00, 45, 40, 'AC', 'TN02CD5678'),
('KPN Travels Sleeper', 'Tirunelveli', 'Chennai', '22:00:00', '04:00:00', 550.00, 35, 30, 'AC', 'TN03EF9012'),

-- Tirunelveli to Madurai
('TNSTC Local', 'Tirunelveli', 'Madurai', '08:00:00', '10:30:00', 150.00, 50, 45, 'Non-AC', 'TN04GH3456'),
('Madurai Express', 'Tirunelveli', 'Madurai', '16:00:00', '18:30:00', 180.00, 45, 40, 'AC', 'TN05IJ7890'),

-- Tirunelveli to Bangalore
('SRS Travels AC', 'Tirunelveli', 'Bangalore', '05:00:00', '15:00:00', 800.00, 40, 35, 'AC', 'TN06KL1234'),
('KPN Volvo', 'Tirunelveli', 'Bangalore', '21:00:00', '07:00:00', 850.00, 45, 40, 'AC', 'TN07MN5678'),

-- Tirunelveli to Coimbatore
('Coimbatore Express', 'Tirunelveli', 'Coimbatore', '07:00:00', '14:00:00', 400.00, 50, 45, 'AC', 'TN08OP9012'),
('SETC Semi Sleeper', 'Tirunelveli', 'Coimbatore', '15:00:00', '22:00:00', 350.00, 55, 50, 'Non-AC', 'TN09QR3456'),

-- Chennai to Madurai
('TNSTC Express', 'Chennai', 'Madurai', '08:00:00', '14:00:00', 300.00, 40, 35, 'AC', 'TN10ST7890'),
('Madurai RRC', 'Chennai', 'Madurai', '16:00:00', '22:00:00', 320.00, 45, 40, 'AC', 'TN11UV1234'),
('Parveen Travels', 'Chennai', 'Madurai', '23:00:00', '05:00:00', 350.00, 35, 30, 'AC', 'TN12WX5678'),

-- Chennai to Bangalore
('KSRTC Volvo', 'Chennai', 'Bangalore', '10:00:00', '16:00:00', 600.00, 45, 40, 'AC', 'KA01YZ9012'),
('SRS Travels AC', 'Chennai', 'Bangalore', '18:00:00', '00:00:00', 650.00, 40, 35, 'AC', 'KA02AB3456'),
('RedBus Premium', 'Chennai', 'Bangalore', '06:00:00', '12:00:00', 700.00, 50, 45, 'AC', 'KA03CD7890'),

-- Chennai to Coimbatore
('SETC AC', 'Chennai', 'Coimbatore', '09:00:00', '15:00:00', 450.00, 40, 35, 'AC', 'TN13EF1234'),
('KPN Travels', 'Chennai', 'Coimbatore', '17:00:00', '23:00:00', 480.00, 45, 40, 'AC', 'TN14GH5678'),

-- Madurai to Bangalore
('SRS Travels', 'Madurai', 'Bangalore', '06:00:00', '14:00:00', 550.00, 40, 35, 'AC', 'KA04IJ9012'),
('Parveen Travels AC', 'Madurai', 'Bangalore', '14:00:00', '22:00:00', 580.00, 45, 40, 'AC', 'KA05KL3456'),

-- Madurai to Coimbatore
('TNSTC Express', 'Madurai', 'Coimbatore', '07:00:00', '11:00:00', 250.00, 50, 45, 'AC', 'TN15MN7890'),
('SETC Volvo', 'Madurai', 'Coimbatore', '15:00:00', '19:00:00', 280.00, 45, 40, 'AC', 'TN16OP1234'),

-- Bangalore to Coimbatore
('KSRTC AC', 'Bangalore', 'Coimbatore', '08:00:00', '12:00:00', 300.00, 40, 35, 'AC', 'KA06QR5678'),
('SRS Travels', 'Bangalore', 'Coimbatore', '16:00:00', '20:00:00', 320.00, 45, 40, 'AC', 'KA07ST9012'),
('RedBus Express', 'Bangalore', 'Coimbatore', '22:00:00', '02:00:00', 350.00, 50, 45, 'AC', 'KA08UV3456');

-- Insert comprehensive train data (2-3 trains per route)
INSERT INTO trains (name, source, destination, departure_time, arrival_time, base_fare, seats_total, seats_available, service, number, quota) VALUES
-- Tirunelveli to Chennai
('Nellai Express', 'Tirunelveli', 'Chennai', '20:00:00', '08:00:00', 350.00, 100, 95, 'Express', '12631', 'General'),
('Kanyakumari Express', 'Tirunelveli', 'Chennai', '22:00:00', '10:00:00', 400.00, 120, 115, 'Superfast', '12633', 'Tatkal'),
('Anantapuri Express', 'Tirunelveli', 'Chennai', '18:00:00', '06:00:00', 380.00, 110, 105, 'Express', '16723', 'AC 3-Tier'),

-- Tirunelveli to Madurai
('Pothigai Express', 'Tirunelveli', 'Madurai', '06:00:00', '08:30:00', 120.00, 80, 75, 'Express', '12662', 'General'),
('Vaigai Express', 'Tirunelveli', 'Madurai', '14:00:00', '16:30:00', 140.00, 90, 85, 'Express', '12635', 'AC Chair Car'),

-- Tirunelveli to Bangalore
('Island Express', 'Tirunelveli', 'Bangalore', '15:00:00', '05:00:00', 650.00, 100, 95, 'Express', '16525', 'AC 2-Tier'),
('Kanyakumari Express', 'Tirunelveli', 'Bangalore', '22:00:00', '12:00:00', 700.00, 120, 115, 'Superfast', '16526', 'AC 3-Tier'),

-- Tirunelveli to Coimbatore
('Pearl City Express', 'Tirunelveli', 'Coimbatore', '19:00:00', '03:00:00', 450.00, 100, 95, 'Express', '12693', 'General'),
('Chennai Express', 'Tirunelveli', 'Coimbatore', '21:00:00', '05:00:00', 480.00, 110, 105, 'Superfast', '12695', 'Tatkal'),

-- Chennai to Madurai
('Vaigai Express', 'Chennai', 'Madurai', '07:00:00', '13:30:00', 250.00, 120, 115, 'Express', '12635', 'General'),
('Pandian Express', 'Chennai', 'Madurai', '21:00:00', '03:30:00', 280.00, 100, 95, 'Superfast', '12637', 'AC Chair Car'),
('Rockfort Express', 'Chennai', 'Madurai', '15:00:00', '21:30:00', 270.00, 110, 105, 'Express', '16177', 'AC 3-Tier'),

-- Chennai to Bangalore
('Shatabdi Express', 'Chennai', 'Bangalore', '07:00:00', '11:00:00', 800.00, 80, 75, 'Shatabdi', '12007', 'AC Chair Car'),
('Udyan Express', 'Chennai', 'Bangalore', '13:00:00', '19:00:00', 600.00, 100, 95, 'Express', '16529', 'General'),
('Karnataka Express', 'Chennai', 'Bangalore', '22:00:00', '04:00:00', 650.00, 120, 115, 'Superfast', '12639', 'AC 2-Tier'),

-- Chennai to Coimbatore
('Cheran Express', 'Chennai', 'Coimbatore', '08:00:00', '14:00:00', 350.00, 100, 95, 'Express', '12674', 'General'),
('Nilgiri Express', 'Chennai', 'Coimbatore', '20:00:00', '02:00:00', 380.00, 110, 105, 'Express', '12671', 'AC Chair Car'),

-- Madurai to Bangalore
('Mysore Express', 'Madurai', 'Bangalore', '16:00:00', '04:00:00', 500.00, 100, 95, 'Express', '16235', 'General'),
('Chamarajanagar Express', 'Madurai', 'Bangalore', '18:00:00', '06:00:00', 550.00, 110, 105, 'Express', '16215', 'AC 3-Tier'),

-- Madurai to Coimbatore
('Palakkad Express', 'Madurai', 'Coimbatore', '05:00:00', '09:00:00', 200.00, 80, 75, 'Express', '16733', 'General'),
('Coimbatore Express', 'Madurai', 'Coimbatore', '13:00:00', '17:00:00', 220.00, 90, 85, 'Express', '16617', 'AC Chair Car'),

-- Bangalore to Coimbatore
('Udagamandalam Express', 'Bangalore', 'Coimbatore', '06:00:00', '10:00:00', 250.00, 100, 95, 'Express', '16527', 'General'),
('Kongu Express', 'Bangalore', 'Coimbatore', '14:00:00', '18:00:00', 280.00, 110, 105, 'Express', '12648', 'AC Chair Car'),
('MGR Chennai Express', 'Bangalore', 'Coimbatore', '22:00:00', '02:00:00', 300.00, 120, 115, 'Superfast', '12657', 'AC 2-Tier');

-- Insert comprehensive flight data (2-3 flights per route)
INSERT INTO flights (name, source, destination, departure_time, arrival_time, base_fare, seats_total, seats_available, service, number, class) VALUES
-- Tirunelveli to Chennai
('Indigo', 'Tirunelveli', 'Chennai', '09:00:00', '10:30:00', 2200.00, 150, 145, 'Domestic', '6E123', 'Economy'),
('Air India Express', 'Tirunelveli', 'Chennai', '14:00:00', '15:30:00', 2400.00, 160, 155, 'Domestic', 'AI456', 'Economy'),
('SpiceJet', 'Tirunelveli', 'Chennai', '18:00:00', '19:30:00', 2100.00, 140, 135, 'Domestic', 'SG789', 'Business'),

-- Tirunelveli to Madurai
('Indigo', 'Tirunelveli', 'Madurai', '11:00:00', '11:45:00', 1800.00, 120, 115, 'Domestic', '6E234', 'Economy'),
('Air India Express', 'Tirunelveli', 'Madurai', '16:00:00', '16:45:00', 1900.00, 130, 125, 'Domestic', 'AI567', 'Economy'),

-- Tirunelveli to Bangalore
('Indigo', 'Tirunelveli', 'Bangalore', '07:00:00', '09:30:00', 3500.00, 150, 145, 'Domestic', '6E345', 'Economy'),
('SpiceJet', 'Tirunelveli', 'Bangalore', '13:00:00', '15:30:00', 3700.00, 140, 135, 'Domestic', 'SG890', 'Business'),

-- Tirunelveli to Coimbatore
('Air India Express', 'Tirunelveli', 'Coimbatore', '08:00:00', '09:45:00', 2800.00, 160, 155, 'Domestic', 'AI678', 'Economy'),
('Indigo', 'Tirunelveli', 'Coimbatore', '15:00:00', '16:45:00', 2600.00, 150, 145, 'Domestic', '6E456', 'Economy'),

-- Chennai to Madurai
('Indigo', 'Chennai', 'Madurai', '10:00:00', '11:30:00', 2500.00, 150, 145, 'Domestic', '6E567', 'Economy'),
('Air India Express', 'Chennai', 'Madurai', '15:00:00', '16:30:00', 2700.00, 160, 155, 'Domestic', 'AI789', 'Economy'),
('SpiceJet', 'Chennai', 'Madurai', '20:00:00', '21:30:00', 2400.00, 140, 135, 'Domestic', 'SG901', 'Business'),

-- Chennai to Bangalore
('Indigo', 'Chennai', 'Bangalore', '09:00:00', '10:30:00', 3200.00, 150, 145, 'Domestic', '6E678', 'Economy'),
('Air India', 'Chennai', 'Bangalore', '12:00:00', '13:30:00', 3800.00, 180, 175, 'Domestic', 'AI890', 'Business'),
('SpiceJet', 'Chennai', 'Bangalore', '16:00:00', '17:30:00', 3400.00, 140, 135, 'Domestic', 'SG012', 'Economy'),

-- Chennai to Coimbatore
('Indigo', 'Chennai', 'Coimbatore', '11:00:00', '12:15:00', 2900.00, 150, 145, 'Domestic', '6E789', 'Economy'),
('Air India Express', 'Chennai', 'Coimbatore', '17:00:00', '18:15:00', 3100.00, 160, 155, 'Domestic', 'AI123', 'Economy'),

-- Madurai to Bangalore
('Indigo', 'Madurai', 'Bangalore', '08:00:00', '10:00:00', 3000.00, 150, 145, 'Domestic', '6E890', 'Economy'),
('SpiceJet', 'Madurai', 'Bangalore', '14:00:00', '16:00:00', 3200.00, 140, 135, 'Domestic', 'SG234', 'Business'),

-- Madurai to Coimbatore
('Air India Express', 'Madurai', 'Coimbatore', '09:00:00', '10:15:00', 2200.00, 160, 155, 'Domestic', 'AI345', 'Economy'),
('Indigo', 'Madurai', 'Coimbatore', '13:00:00', '14:15:00', 2400.00, 150, 145, 'Domestic', '6E901', 'Economy'),

-- Bangalore to Coimbatore
('Indigo', 'Bangalore', 'Coimbatore', '10:00:00', '11:15:00', 1800.00, 150, 145, 'Domestic', '6E012', 'Economy'),
('Air India Express', 'Bangalore', 'Coimbatore', '15:00:00', '16:15:00', 2000.00, 160, 155, 'Domestic', 'AI456', 'Economy'),
('SpiceJet', 'Bangalore', 'Coimbatore', '19:00:00', '20:15:00', 1900.00, 140, 135, 'Domestic', 'SG567', 'Business');
