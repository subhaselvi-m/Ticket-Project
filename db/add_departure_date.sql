-- Add departure_date field to buses table
ALTER TABLE buses ADD COLUMN departure_date DATE;

-- Add departure_date field to trains table
ALTER TABLE trains ADD COLUMN departure_date DATE;

-- Add departure_date field to flights table
ALTER TABLE flights ADD COLUMN departure_date DATE;
