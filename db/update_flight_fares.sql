-- Update flight fares to at least 5000 rupees
UPDATE flights SET base_fare = 5000.00 WHERE base_fare < 5000.00;
