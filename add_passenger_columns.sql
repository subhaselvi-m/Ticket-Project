-- Add age and gender columns to bookings table
ALTER TABLE bookings ADD COLUMN age INT;
ALTER TABLE bookings ADD COLUMN gender VARCHAR(10);
