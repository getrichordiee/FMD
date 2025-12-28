BEGIN;

-- Enriched view for analytics and reporting (joins operational + staging sources)
CREATE OR REPLACE VIEW v_repairs_enriched AS
SELECT
    ro.repair_id,
    ro.status,
    ro.received_at,
    ro.closed_at,
    ro.labor_cost,

    d.device_id,
    d.brand,
    d.model,
    d.serial_no,

    c.customer_id,
    c.fullname AS customer_fullname,
    c.phone    AS customer_phone,
    c.email    AS customer_email,

    t.technician_id,
    t.fullname AS technician_fullname,

    COALESCE(SUM(rp.qty * rp.price_at_use), 0)::NUMERIC(12,2) AS parts_cost,
    (ro.labor_cost + COALESCE(SUM(rp.qty * rp.price_at_use), 0))::NUMERIC(12,2) AS total_cost,
    CASE WHEN ro.closed_at IS NOT NULL THEN (ro.closed_at - ro.received_at) END AS repair_duration,

    wl.warranty_status,
    wl.expires_at AS warranty_expires_at,
    wl.checked_at AS warranty_checked_at
FROM repair_orders ro
JOIN devices d ON d.device_id = ro.device_id
JOIN customers c ON c.customer_id = d.customer_id
LEFT JOIN technicians t ON t.technician_id = ro.technician_id
LEFT JOIN repair_part rp ON rp.repair_id = ro.repair_id
LEFT JOIN LATERAL (
    SELECT sw.warranty_status, sw.expires_at, sw.checked_at
    FROM stg_warranty sw
    WHERE sw.serial_no = d.serial_no AND sw.error IS NULL
    ORDER BY sw.checked_at DESC
    LIMIT 1
) wl ON TRUE
GROUP BY
    ro.repair_id,
    d.device_id,
    c.customer_id,
    t.technician_id,
    wl.warranty_status,
    wl.expires_at,
    wl.checked_at;

COMMIT;
