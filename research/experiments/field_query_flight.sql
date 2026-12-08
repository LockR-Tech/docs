-- Read-only record of one drone delivery to CAB-TU01, for the field observation of 04/12/2026 (order #251).
-- No personal data, addresses or coordinates are selected; the flight track is summarised per source and stage.
-- Run on the production database by the team:
--   psql ... -X -q -A -F '|' -v code=ORD-20261204-MQS6C0 -f field_query_flight.sql > flight_raw.txt
-- then:  python field_flight.py flight_raw.txt
\pset pager off
\pset footer off
\connect order_db
SET default_transaction_read_only = on;
SELECT id AS order_id FROM order_schema.orders WHERE order_code = :'code' \gset
\echo '## order'
SELECT id, order_code, fulfillment_mode, status, created_at FROM order_schema.orders WHERE id = :order_id;
\echo '## mission'
SELECT drone_code, status, payload_weight_grams, battery_percent_at_launch, loaded_at, launching_at, landed_at, deposited_at
FROM order_schema.drone_missions WHERE order_id = :order_id;
\echo '## history'
SELECT new_status, location_source, created_at FROM order_schema.order_status_history
WHERE order_id = :order_id ORDER BY created_at, id;
\echo '## session'
SELECT mode, state, locker_id, lid_opened_at, completed_at, created_at FROM order_schema.drone_delivery_sessions
WHERE order_id = :order_id ORDER BY created_at;
SELECT locker_id, created_at - interval '5 minutes' AS t0, completed_at + interval '2 minutes' AS t1
FROM order_schema.drone_delivery_sessions WHERE order_id = :order_id ORDER BY created_at LIMIT 1 \gset
\echo '## comm'
SELECT event_type, direction, created_at, retry_count, coalesce(error_code, ''),
       coalesce(p ->> 'timestamp', ''), coalesce(p ->> 'status', ''), coalesce(p ->> 'hwState', ''),
       coalesce(p ->> 'lidConfirmation', ''), coalesce(p ->> 'revolutions', ''), coalesce(p ->> 'duplicate', ''),
       coalesce(p ->> 'releaseMethod', ''), coalesce(p ->> 'releasedAt', ''), coalesce(p ->> 'releaseDurationSeconds', ''),
       coalesce(p ->> 'distanceM', ''), coalesce(p ->> 'stableFrames', ''), coalesce(p ->> 'stableSeconds', '')
FROM (SELECT l.*, CASE WHEN l.payload LIKE '{%' THEN l.payload::jsonb END AS p
      FROM order_schema.drone_locker_comm_logs l WHERE l.order_id = :order_id) x
ORDER BY created_at, id;
\echo '## track'
SELECT source, stage, count(*), min(recorded_at), max(recorded_at), count(altitude_m), count(battery_percent)
FROM order_schema.drone_flight_track_points WHERE order_id = :order_id
GROUP BY source, stage ORDER BY min(recorded_at);
\echo '## track all'
SELECT source, count(*), count(DISTINCT order_id), min(recorded_at), max(recorded_at)
FROM order_schema.drone_flight_track_points GROUP BY source ORDER BY source;
\echo '## sessions by order mode'
SELECT o.fulfillment_mode, count(*), sum((s.state = 'READY_FOR_PICKUP')::int), min(s.created_at)::date, max(s.created_at)::date
FROM order_schema.drone_delivery_sessions s JOIN order_schema.orders o ON o.id = s.order_id
WHERE s.locker_id = :locker_id GROUP BY o.fulfillment_mode ORDER BY 1;
\connect iot_db
SET default_transaction_read_only = on;
\echo '## cabinet'
SELECT action, coalesce(revolutions::text, ''), status, occurred_at, created_at FROM iot_schema.cabinet_control_logs
WHERE locker_id = :locker_id AND source = 'CABINET' AND occurred_at BETWEEN :'t0' AND :'t1' ORDER BY occurred_at, id;
\connect locker_db
SET default_transaction_read_only = on;
\echo '## drone log'
SELECT component, event_type, result, created_at FROM locker_schema.drone_iot_logs
WHERE order_id = :order_id ORDER BY created_at, id;
