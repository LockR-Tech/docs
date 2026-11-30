-- Read-only: time stamps needed for two partial latencies of the deployed system. No personal data is selected.
-- Run on the production database by the team:  psql ... -X -q -A -F '|' -f field_query_latency.sql > raw.txt
-- then:  python field_latency.py raw.txt          (demonstration rows, ids 800000-949999, are excluded)
\pset pager off
\pset footer off
\pset tuples_only on
\connect order_db
SET default_transaction_read_only = on;
\echo '## history'
SELECT order_id, new_status, created_at FROM order_schema.order_status_history
WHERE NOT (order_id BETWEEN 800000 AND 949999) AND created_at >= '2026-10-20' ORDER BY created_at;
\connect notification_db
SET default_transaction_read_only = on;
\echo '## notifications'
SELECT reference_id, type, created_at FROM notification_schema.notifications
WHERE type = 'ORDER_STATUS_CHANGED' AND NOT (id BETWEEN 800000 AND 949999)
  AND NOT (reference_id BETWEEN 800000 AND 949999) AND created_at >= '2026-10-20' ORDER BY created_at;
\connect iot_db
SET default_transaction_read_only = on;
\echo '## relay'
SELECT box_number, occurred_at FROM iot_schema.cabinet_control_logs
WHERE locker_id = 7 AND source = 'CABINET' AND action = 'BOX_OPEN' ORDER BY occurred_at;
\echo '## result'
SELECT 'WEB', status, created_at FROM iot_schema.cabinet_control_logs
WHERE locker_id = 7 AND source = 'WEB' AND action = 'BOX_OPEN' ORDER BY created_at;
SELECT 'ACCESS', result, created_at FROM iot_schema.box_access_logs
WHERE locker_id = 7 AND credential_type IN ('PIN_OR_QR', 'ACCESS_CODE', 'MASTER')
  AND NOT (id BETWEEN 800000 AND 949999) AND created_at >= '2026-11-04' ORDER BY created_at;
