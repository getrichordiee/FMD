#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"

echo "1) Create customer"
curl -s -X POST "$BASE_URL/customers" -H "Content-Type: application/json" -d '{
  "fullname": "Пётр Сидоров",
  "phone": "+7-900-000-00-03",
  "email": "petr.sidorov@example.com"
}' | jq .

echo "2) Create device"
curl -s -X POST "$BASE_URL/devices" -H "Content-Type: application/json" -d '{
  "customer_id": 3,
  "brand": "Lenovo",
  "model": "Laptop ThinkPad",
  "serial_no": "LAP-0002"
}' | jq .

echo "3) Create ticket"
curl -s -X POST "$BASE_URL/tickets" -H "Content-Type: application/json" -d '{
  "device_id": 4,
  "channel": "WEB",
  "symptoms": "Не заряжается",
  "description": "После замены блока питания не заряжается",
  "status": "OPEN"
}' | jq .

echo "4) Create repair"
curl -s -X POST "$BASE_URL/repairs" -H "Content-Type: application/json" -d '{
  "device_id": 4,
  "technician_id": 1,
  "ticket_id": 3,
  "status": "NEW",
  "labor_cost": 0
}' | jq .

echo "5) Upload deliveries CSV"
curl -s -X POST "$BASE_URL/integration/deliveries/upload" -F "file=@data/sample_deliveries.csv" | jq .

echo "6) Sync warranty for all devices"
curl -s -X POST "$BASE_URL/integration/warranty/sync" | jq .

echo "7) Analytics: avg repair time"
curl -s "$BASE_URL/analytics/avg-repair-time" | jq .

echo "8) Export JSON"
curl -s "$BASE_URL/export/json" | jq '.meta'

echo "Done."
