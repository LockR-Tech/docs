-- Read-only field record of the drone-lid sessions of CAB-TU01 (locker 7). No personal data is selected.
-- Run on the production database by the team:  psql ... -A -F '|' -f field_query.sql > field_raw.txt
-- then:  python field_analysis.py field_raw.txt
\pset pager off
\pset footer off
\connect order_db
SET default_transaction_read_only = on;
\echo '## sessions'
SELECT row_number() OVER (ORDER BY created_at) AS n, mode, state, created_at, lid_opened_at, completed_at, error_code,
       round(extract(epoch FROM lid_opened_at - created_at)::numeric, 1) AS open_s,
       round(extract(epoch FROM completed_at - created_at)::numeric, 1) AS total_s
FROM order_schema.drone_delivery_sessions WHERE locker_id = 7 ORDER BY created_at;
\echo '## one line per session from the log'
SELECT s.n, l.event_type, l.direction, round(extract(epoch FROM l.created_at - s.created_at)::numeric, 2) AS t_s,
       l.retry_count, l.error_code,
       substring(l.payload FROM '"releaseMethod"\s*:\s*"([A-Z_]+)"') AS method,
       substring(l.payload FROM '"lidConfirmation"\s*:\s*"([A-Z_]+)"') AS confirm,
       substring(l.payload FROM '"releasedAt"\s*:\s*"([^"]+)"') AS released_at,
       substring(l.payload FROM '"revolutions"\s*:\s*([0-9.]+)') AS revs
FROM order_schema.drone_locker_comm_logs l
JOIN (SELECT session_id, created_at, row_number() OVER (ORDER BY created_at) AS n
      FROM order_schema.drone_delivery_sessions WHERE locker_id = 7) s ON s.session_id = l.session_id
ORDER BY s.n, l.created_at, l.id;
