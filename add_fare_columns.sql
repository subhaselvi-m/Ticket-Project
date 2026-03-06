-- Add sl_fare and tatkal_fare columns to trains table
ALTER TABLE trains ADD COLUMN sl_fare DECIMAL(10,2);
ALTER TABLE trains ADD COLUMN tatkal_fare DECIMAL(10,2);

-- Update existing trains with sample fare data
-- Nellai Express
UPDATE trains SET sl_fare = 250.00, tatkal_fare = 350.00 WHERE name = 'Nellai Express';
-- Kanyakumari Express
UPDATE trains SET sl_fare = 280.00, tatkal_fare = 380.00 WHERE name = 'Kanyakumari Express';
-- Anantapuri Express
UPDATE trains SET sl_fare = 270.00, tatkal_fare = 370.00 WHERE name = 'Anantapuri Express';
-- Pothigai Express
UPDATE trains SET sl_fare = 100.00, tatkal_fare = 150.00 WHERE name = 'Pothigai Express';
-- Vaigai Express (Tirunelveli to Madurai)
UPDATE trains SET sl_fare = 120.00, tatkal_fare = 170.00 WHERE name = 'Vaigai Express' AND source = 'Tirunelveli';
-- Island Express
UPDATE trains SET sl_fare = 550.00, tatkal_fare = 700.00 WHERE name = 'Island Express';
-- Pearl City Express
UPDATE trains SET sl_fare = 380.00, tatkal_fare = 480.00 WHERE name = 'Pearl City Express';
-- Chennai Express (Tirunelveli to Coimbatore)
UPDATE trains SET sl_fare = 400.00, tatkal_fare = 500.00 WHERE name = 'Chennai Express' AND source = 'Tirunelveli';
-- Vaigai Express (Chennai to Madurai)
UPDATE trains SET sl_fare = 200.00, tatkal_fare = 280.00 WHERE name = 'Vaigai Express' AND source = 'Chennai';
-- Pandian Express
UPDATE trains SET sl_fare = 220.00, tatkal_fare = 300.00 WHERE name = 'Pandian Express';
-- Rockfort Express
UPDATE trains SET sl_fare = 210.00, tatkal_fare = 290.00 WHERE name = 'Rockfort Express';
-- Shatabdi Express
UPDATE trains SET sl_fare = 650.00, tatkal_fare = 850.00 WHERE name = 'Shatabdi Express';
-- Udyan Express
UPDATE trains SET sl_fare = 500.00, tatkal_fare = 650.00 WHERE name = 'Udyan Express';
-- Karnataka Express
UPDATE trains SET sl_fare = 550.00, tatkal_fare = 700.00 WHERE name = 'Karnataka Express';
-- Cheran Express
UPDATE trains SET sl_fare = 280.00, tatkal_fare = 380.00 WHERE name = 'Cheran Express';
-- Nilgiri Express
UPDATE trains SET sl_fare = 300.00, tatkal_fare = 400.00 WHERE name = 'Nilgiri Express';
-- Mysore Express
UPDATE trains SET sl_fare = 420.00, tatkal_fare = 550.00 WHERE name = 'Mysore Express';
-- Chamarajanagar Express
UPDATE trains SET sl_fare = 450.00, tatkal_fare = 580.00 WHERE name = 'Chamarajanagar Express';
-- Palakkad Express
UPDATE trains SET sl_fare = 160.00, tatkal_fare = 220.00 WHERE name = 'Palakkad Express';
-- Coimbatore Express (Madurai to Coimbatore)
UPDATE trains SET sl_fare = 180.00, tatkal_fare = 240.00 WHERE name = 'Coimbatore Express' AND source = 'Madurai';
-- Udagamandalam Express
UPDATE trains SET sl_fare = 200.00, tatkal_fare = 270.00 WHERE name = 'Udagamandalam Express';
-- Kongu Express
UPDATE trains SET sl_fare = 220.00, tatkal_fare = 290.00 WHERE name = 'Kongu Express';
-- MGR Chennai Express
UPDATE trains SET sl_fare = 240.00, tatkal_fare = 320.00 WHERE name = 'MGR Chennai Express';
