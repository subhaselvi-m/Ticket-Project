-- Add payable_amount column to trains table
ALTER TABLE trains ADD COLUMN payable_amount DECIMAL(10,2) AFTER base_fare;

-- Set default payable_amount to base_fare for existing trains
UPDATE trains SET payable_amount = base_fare WHERE payable_amount IS NULL;
