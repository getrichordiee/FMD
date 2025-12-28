-- Schema for "Service Center Repair Electronics" domain
-- Designed to match the coursework specifications: customers/devices/repair_orders/repair_part
-- plus additional entities required by the ER model: support_tickets, technicians, parts, suppliers,
-- and staging tables for integration (stg_*).

BEGIN;

-- Core reference tables
CREATE TABLE IF NOT EXISTS customers (
    customer_id SERIAL PRIMARY KEY,
    fullname    TEXT NOT NULL,
    phone       TEXT,
    email       TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS technicians (
    technician_id SERIAL PRIMARY KEY,
    fullname      TEXT NOT NULL,
    phone         TEXT,
    email         TEXT UNIQUE,
    is_active     BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id SERIAL PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    phone       TEXT,
    email       TEXT,
    address     TEXT
);

CREATE TABLE IF NOT EXISTS parts (
    part_id    SERIAL PRIMARY KEY,
    supplier_id INT REFERENCES suppliers(supplier_id) ON DELETE SET NULL,
    sku        TEXT NOT NULL UNIQUE,
    name       TEXT NOT NULL,
    unit_price NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (unit_price >= 0),
    stock_qty  INT NOT NULL DEFAULT 0 CHECK (stock_qty >= 0)
);

-- Devices belong to customers
CREATE TABLE IF NOT EXISTS devices (
    device_id   SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    brand       TEXT NOT NULL,
    model       TEXT NOT NULL,
    serial_no   TEXT NOT NULL UNIQUE
);

-- Support tickets (appeals) from different channels
CREATE TABLE IF NOT EXISTS support_tickets (
    ticket_id   SERIAL PRIMARY KEY,
    device_id   INT NOT NULL REFERENCES devices(device_id) ON DELETE CASCADE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    channel     TEXT NOT NULL CHECK (channel IN ('PHONE','WEB','MESSENGER','OTHER')),
    symptoms    TEXT NOT NULL,
    description TEXT,
    status      TEXT NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN','IN_PROGRESS','CLOSED'))
);

-- Repair orders
CREATE TABLE IF NOT EXISTS repair_orders (
    repair_id      SERIAL PRIMARY KEY,
    device_id      INT NOT NULL REFERENCES devices(device_id) ON DELETE RESTRICT,
    technician_id  INT REFERENCES technicians(technician_id) ON DELETE SET NULL,
    ticket_id      INT UNIQUE REFERENCES support_tickets(ticket_id) ON DELETE SET NULL,
    received_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    closed_at      TIMESTAMPTZ,
    status         TEXT NOT NULL DEFAULT 'NEW'
                   CHECK (status IN ('NEW','IN_PROGRESS','WAITING_PART','DONE','CANCELLED')),
    labor_cost     NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (labor_cost >= 0),
    CHECK (closed_at IS NULL OR closed_at >= received_at)
);

-- Parts usage in repairs (M:N implemented through repair_part)
CREATE TABLE IF NOT EXISTS repair_part (
    use_id       SERIAL PRIMARY KEY,
    repair_id    INT NOT NULL REFERENCES repair_orders(repair_id) ON DELETE CASCADE,
    part_id      INT NOT NULL REFERENCES parts(part_id) ON DELETE RESTRICT,
    qty          INT NOT NULL CHECK (qty > 0),
    price_at_use NUMERIC(10,2) NOT NULL CHECK (price_at_use >= 0)
);

-- Staging: deliveries from CSV suppliers
CREATE TABLE IF NOT EXISTS stg_deliveries (
    stg_id        SERIAL PRIMARY KEY,
    loaded_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    source_file   TEXT,
    supplier_name TEXT NOT NULL,
    sku           TEXT NOT NULL,
    part_name     TEXT NOT NULL,
    qty           INT NOT NULL CHECK (qty > 0),
    price         NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    delivered_at  DATE,
    is_processed  BOOLEAN NOT NULL DEFAULT FALSE,
    error         TEXT
);

-- Staging: warranty from external API
CREATE TABLE IF NOT EXISTS stg_warranty (
    stg_id       SERIAL PRIMARY KEY,
    checked_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    serial_no    TEXT NOT NULL,
    warranty_status TEXT,
    expires_at   DATE,
    raw_json     JSONB,
    error        TEXT
);

-- Performance indexes (as required)
CREATE INDEX IF NOT EXISTS idx_repair_orders_status ON repair_orders(status);
CREATE INDEX IF NOT EXISTS idx_devices_serial_no ON devices(serial_no);
CREATE INDEX IF NOT EXISTS idx_parts_sku ON parts(sku);

-- Helpful indexes
CREATE INDEX IF NOT EXISTS idx_repair_orders_device_id ON repair_orders(device_id);
CREATE INDEX IF NOT EXISTS idx_repair_orders_technician_id ON repair_orders(technician_id);
CREATE INDEX IF NOT EXISTS idx_repair_part_repair_id ON repair_part(repair_id);
CREATE INDEX IF NOT EXISTS idx_repair_part_part_id ON repair_part(part_id);
CREATE INDEX IF NOT EXISTS idx_stg_warranty_serial_no ON stg_warranty(serial_no);

-- Trigger-based inventory control: decrement stock on write-off
CREATE OR REPLACE FUNCTION fn_repair_part_decrement_stock()
RETURNS trigger AS $$
DECLARE
    current_stock INT;
BEGIN
    SELECT stock_qty INTO current_stock
    FROM parts
    WHERE part_id = NEW.part_id
    FOR UPDATE;

    IF current_stock IS NULL THEN
        RAISE EXCEPTION 'Part % not found', NEW.part_id;
    END IF;

    IF current_stock < NEW.qty THEN
        RAISE EXCEPTION 'Insufficient stock for part_id %, requested %, available %',
            NEW.part_id, NEW.qty, current_stock;
    END IF;

    UPDATE parts
    SET stock_qty = stock_qty - NEW.qty
    WHERE part_id = NEW.part_id;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_repair_part_decrement_stock ON repair_part;
CREATE TRIGGER trg_repair_part_decrement_stock
BEFORE INSERT ON repair_part
FOR EACH ROW
EXECUTE FUNCTION fn_repair_part_decrement_stock();

-- Restore stock on delete (audit-safe undo)
CREATE OR REPLACE FUNCTION fn_repair_part_restore_stock()
RETURNS trigger AS $$
BEGIN
    UPDATE parts
    SET stock_qty = stock_qty + OLD.qty
    WHERE part_id = OLD.part_id;
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_repair_part_restore_stock ON repair_part;
CREATE TRIGGER trg_repair_part_restore_stock
AFTER DELETE ON repair_part
FOR EACH ROW
EXECUTE FUNCTION fn_repair_part_restore_stock();

COMMIT;
