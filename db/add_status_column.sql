    -- Add status column to existing bookings table
USE ticket_fare;

ALTER TABLE bookings
ADD COLUMN status ENUM('active', 'cancelled') DEFAULT 'active' AFTER total_fare;

-- Update any existing bookings to have active status
UPDATE bookings SET status = 'active' WHERE status IS NULL;
