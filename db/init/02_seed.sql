BEGIN;

-- Customers
INSERT INTO customers(fullname, phone, email) VALUES
('Иван Петров', '+7-900-000-00-01', 'ivan.petrov@example.com'),
('Анна Иванова', '+7-900-000-00-02', 'anna.ivanova@example.com')
ON CONFLICT DO NOTHING;

-- Technicians
INSERT INTO technicians(fullname, phone, email) VALUES
('Алексей Смирнов', '+7-900-100-00-01', 'smirnov.tech@example.com'),
('Мария Кузнецова', '+7-900-100-00-02', 'kuznetsova.tech@example.com')
ON CONFLICT DO NOTHING;

-- Suppliers
INSERT INTO suppliers(name, phone, email, address) VALUES
('TechParts LLC', '+1-555-0100', 'sales@techparts.example', 'Warehouse 1'),
('MobileSpare Inc', '+1-555-0200', 'sales@mobilespare.example', 'Warehouse 2')
ON CONFLICT DO NOTHING;

-- Parts
INSERT INTO parts(supplier_id, sku, name, unit_price, stock_qty)
SELECT s.supplier_id, p.sku, p.name, p.unit_price, p.stock_qty
FROM (VALUES
    ('TechParts LLC','PS5-FAN-01','PS5 Cooling Fan', 2500.00, 10),
    ('TechParts LLC','LAP-BATT-13','Laptop Battery 13"', 5900.00, 5),
    ('MobileSpare Inc','IPH-DISP-13','iPhone 13 Display', 12500.00, 3)
) AS p(supplier_name, sku, name, unit_price, stock_qty)
JOIN suppliers s ON s.name = p.supplier_name
ON CONFLICT (sku) DO NOTHING;

-- Devices
INSERT INTO devices(customer_id, brand, model, serial_no) VALUES
(1, 'Sony', 'PlayStation 5', 'PS5-0001'),
(1, 'Dell', 'XPS 13 Laptop', 'LAP-0001'),
(2, 'Apple', 'iPhone 13', 'IPH-0001')
ON CONFLICT (serial_no) DO NOTHING;

-- Support tickets
INSERT INTO support_tickets(device_id, channel, symptoms, description, status) VALUES
(1, 'PHONE', 'Не включается', 'Клиент сообщает: консоль не включается после скачка напряжения', 'OPEN'),
(3, 'WEB', 'Разбит экран', 'Разбит экран, сенсор не работает', 'OPEN')
ON CONFLICT DO NOTHING;

-- Repair orders
INSERT INTO repair_orders(device_id, technician_id, ticket_id, received_at, status, labor_cost)
VALUES
(1, 1, 1, now() - interval '3 days', 'IN_PROGRESS', 1500.00),
(3, 2, 2, now() - interval '1 day', 'WAITING_PART', 2000.00)
ON CONFLICT DO NOTHING;

-- Parts write-off (will decrement stock via trigger)
INSERT INTO repair_part(repair_id, part_id, qty, price_at_use)
SELECT 1, part_id, 1, unit_price FROM parts WHERE sku = 'PS5-FAN-01'
ON CONFLICT DO NOTHING;

COMMIT;
