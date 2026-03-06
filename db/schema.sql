-- Database Schema for Dynamic Ticket Fare Optimizer

CREATE DATABASE IF NOT EXISTS ticket_fare;
USE ticket_fare;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    password VARCHAR(255) NOT NULL,
    security_question VARCHAR(255),
    security_answer VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Buses table
CREATE TABLE IF NOT EXISTS buses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    source VARCHAR(255) NOT NULL,
    destination VARCHAR(255) NOT NULL,
    departure_time TIME,
    arrival_time TIME,
    base_fare DECIMAL(10,2),
    seats_total INT,
    seats_available INT,
    service VARCHAR(255),
    number VARCHAR(255)
);

-- Trains table
CREATE TABLE IF NOT EXISTS trains (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    source VARCHAR(255) NOT NULL,
    destination VARCHAR(255) NOT NULL,
    departure_time TIME,
    arrival_time TIME,
    base_fare DECIMAL(10,2),
    payable_amount DECIMAL(10,2),
    seats_total INT,
    seats_available INT,
    service VARCHAR(255),
    number VARCHAR(255),
    quota VARCHAR(255)
);

-- Flights table
CREATE TABLE IF NOT EXISTS flights (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    source VARCHAR(255) NOT NULL,
    destination VARCHAR(255) NOT NULL,
    departure_time TIME,
    arrival_time TIME,
    base_fare DECIMAL(10,2),
    seats_total INT,
    seats_available INT,
    service VARCHAR(255),
    number VARCHAR(255),
    class VARCHAR(255)
);

-- Bookings table
CREATE TABLE IF NOT EXISTS bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    mode ENUM('bus', 'train', 'flight') NOT NULL,
    seat VARCHAR(10),
    fare DECIMAL(10,2),
    passenger_name VARCHAR(255),
    pickup_point VARCHAR(255),
    drop_point VARCHAR(255),
    booking_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_fare DECIMAL(10,2),
    status ENUM('active', 'cancelled') DEFAULT 'active',
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Reviews table
CREATE TABLE IF NOT EXISTS reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    booking_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    mode ENUM('bus', 'train', 'flight') NOT NULL,
    rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
    review_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (booking_id) REFERENCES bookings(id)
);

-- Settings table
CREATE TABLE IF NOT EXISTS settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    key_name VARCHAR(255) UNIQUE NOT NULL,
    value VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Insert sample data for buses
INSERT INTO buses (name, source, destination, departure_time, arrival_time, base_fare, seats_total, seats_available, service, number) VALUES
('TNSTC Express', 'Chennai', 'Madurai', '08:00:00', '14:00:00', 500.00, 40, 35, 'AC', 'TN01AB1234'),
('KSRTC Volvo', 'Bangalore', 'Chennai', '10:00:00', '16:00:00', 600.00, 45, 40, 'AC', 'KA02CD5678'),
('SETC Semi Sleeper', 'Tirunelveli', 'Chennai', '06:00:00', '12:00:00', 450.00, 50, 45, 'Non-AC', 'TN03EF9012');

-- Insert sample data for trains
INSERT INTO trains (name, source, destination, departure_time, arrival_time, base_fare, seats_total, seats_available, service, number, quota) VALUES
('Chennai Express', 'Chennai', 'Madurai', '22:00:00', '06:00:00', 300.00, 100, 95, 'Express', '12631', 'General'),
('Kanyakumari Express', 'Tirunelveli', 'Chennai', '20:00:00', '08:00:00', 350.00, 120, 115, 'Superfast', '12633', 'Tatkal'),
('Shatabdi Express', 'Bangalore', 'Chennai', '07:00:00', '11:00:00', 800.00, 80, 75, 'Shatabdi', '12007', 'AC Chair Car');

-- Insert sample data for flights
INSERT INTO flights (name, source, destination, departure_time, arrival_time, base_fare, seats_total, seats_available, service, number, class) VALUES
('Indigo Flight', 'Chennai', 'Bangalore', '09:00:00', '10:30:00', 2500.00, 150, 145, 'Domestic', '6E123', 'Economy'),
('Air India Express', 'Madurai', 'Chennai', '11:00:00', '12:30:00', 2200.00, 160, 155, 'Domestic', 'AI456', 'Economy'),
('SpiceJet', 'Tirunelveli', 'Bangalore', '14:00:00', '16:00:00', 2800.00, 140, 135, 'Domestic', 'SG789', 'Business');
